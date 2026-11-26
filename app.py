from flask import Flask, render_template, request, redirect, url_for, flash, send_file, abort
from pathlib import Path
from io import BytesIO
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from data_manager import (
    SUBJECTS, load_students, save_students, add_student_record,
    update_student_record, delete_student_record, find_student,
    calculate_average, calculate_grade, weak_subjects, subject_averages
)
from report_generator import generate_student_report, generate_class_report

BASE_DIR = Path(__file__).resolve().parent
GRAPH_DIR = BASE_DIR / "graphs"
REPORT_DIR = BASE_DIR / "reports"

app = Flask(__name__)
app.config["SECRET_KEY"] = "replace-this-with-a-random-secret-key"


@app.context_processor
def inject_globals():
    return {"subjects": SUBJECTS}


@app.route("/")
def dashboard():
    students = load_students()
    ranked = sorted(students, key=calculate_average, reverse=True)
    class_average = round(sum(map(calculate_average, students)) / len(students), 2) if students else 0
    topper = ranked[0] if ranked else None
    return render_template(
        "index.html", students=students, total_students=len(students),
        class_average=class_average, topper=topper, ranked=ranked[:5],
        calculate_average=calculate_average, calculate_grade=calculate_grade,
        weak_subjects=weak_subjects
    )


@app.route("/add", methods=["GET", "POST"])
def add_student():
    if request.method == "POST":
        student = {"student_id": request.form.get("student_id", "").strip(),
                   "name": request.form.get("name", "").strip()}
        try:
            for subject in SUBJECTS:
                raw = request.form.get(subject, "").strip()
                marks = float(raw)
                if not 0 <= marks <= 100:
                    raise ValueError
                student[subject] = marks
            add_student_record(student)
        except ValueError:
            flash("Har subject ke marks 0 se 100 ke beech valid number hone chahiye.", "error")
            return render_template("add_student.html", form=request.form)
        except (KeyError, FileExistsError) as exc:
            flash(str(exc), "error")
            return render_template("add_student.html", form=request.form)
        flash("Student successfully add ho gaya.", "success")
        return redirect(url_for("dashboard"))
    return render_template("add_student.html", form={})


@app.route("/search", methods=["GET", "POST"])
def search_student():
    query = request.values.get("q", "").strip()
    results = []
    if query:
        q = query.casefold()
        results = [s for s in load_students()
                   if q in s["student_id"].casefold() or q in s["name"].casefold()]
    return render_template("search.html", query=query, results=results,
                           calculate_average=calculate_average, calculate_grade=calculate_grade)


@app.route("/student/<student_id>")
def student_detail(student_id):
    student = find_student(load_students(), student_id)
    if not student:
        abort(404)
    return render_template("student_detail.html", student=student,
                           average=calculate_average(student),
                           grade=calculate_grade(calculate_average(student)),
                           weak=weak_subjects(student))


@app.route("/edit/<student_id>", methods=["GET", "POST"])
def edit_student(student_id):
    student = find_student(load_students(), student_id)
    if not student:
        abort(404)
    if request.method == "POST":
        updated = {"student_id": student_id, "name": request.form.get("name", "").strip()}
        try:
            if not updated["name"]:
                raise ValueError("Student name blank nahi ho sakta.")
            for subject in SUBJECTS:
                marks = float(request.form.get(subject, ""))
                if not 0 <= marks <= 100:
                    raise ValueError("Marks 0 se 100 ke beech hone chahiye.")
                updated[subject] = marks
            update_student_record(student_id, updated)
        except ValueError as exc:
            flash(str(exc), "error")
            return render_template("edit_student.html", student=updated)
        flash("Student record update ho gaya.", "success")
        return redirect(url_for("student_detail", student_id=student_id))
    return render_template("edit_student.html", student=student)


@app.post("/delete/<student_id>")
def delete_student(student_id):
    if delete_student_record(student_id):
        flash("Student record delete ho gaya.", "success")
    else:
        flash("Student record nahi mila.", "error")
    return redirect(url_for("dashboard"))


@app.route("/analytics")
def analytics():
    students = load_students()
    averages = subject_averages(students)
    ranked = sorted(students, key=calculate_average, reverse=True)
    grade_counts = {g: 0 for g in ["A", "B", "C", "D", "F"]}
    for student in students:
        grade_counts[calculate_grade(calculate_average(student))] += 1
    return render_template("analytics.html", students=students, averages=averages,
                           ranked=ranked, grade_counts=grade_counts,
                           calculate_average=calculate_average,
                           calculate_grade=calculate_grade)


@app.route("/graphs/<chart_type>.png")
def graph_image(chart_type):
    students = load_students()
    if not students:
        abort(404)
    fig, ax = plt.subplots(figsize=(9, 4.8))
    if chart_type == "subjects":
        values = subject_averages(students)
        ax.bar(list(values), list(values.values()))
        ax.set_title("Subject-wise Class Average")
        ax.set_ylabel("Average marks")
        ax.set_ylim(0, 100)
        ax.tick_params(axis="x", rotation=15)
    elif chart_type == "students":
        ranked = sorted(students, key=calculate_average, reverse=True)
        ax.bar([s["name"] for s in ranked], [calculate_average(s) for s in ranked])
        ax.set_title("Student Performance Comparison")
        ax.set_ylabel("Overall average")
        ax.set_ylim(0, 100)
        ax.tick_params(axis="x", rotation=25)
    elif chart_type == "grades":
        counts = {g: 0 for g in ["A", "B", "C", "D", "F"]}
        for s in students:
            counts[calculate_grade(calculate_average(s))] += 1
        ax.bar(list(counts), list(counts.values()))
        ax.set_title("Grade Distribution")
        ax.set_ylabel("Number of students")
    else:
        abort(404)
    ax.grid(axis="y", alpha=.2)
    fig.tight_layout()
    output = BytesIO()
    fig.savefig(output, format="png", dpi=150)
    plt.close(fig)
    output.seek(0)
    return send_file(output, mimetype="image/png")


@app.route("/report/student/<student_id>")
def student_report(student_id):
    student = find_student(load_students(), student_id)
    if not student:
        abort(404)
    path = generate_student_report(student)
    return send_file(path, as_attachment=True, download_name=Path(path).name)


@app.route("/report/class")
def class_report():
    students = load_students()
    if not students:
        flash("Report banane ke liye pehle student add karo.", "error")
        return redirect(url_for("dashboard"))
    path = generate_class_report(students)
    return send_file(path, as_attachment=True, download_name=Path(path).name)


@app.errorhandler(404)
def not_found(_error):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5001, debug=True)
