from pathlib import Path
from datetime import datetime
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from data_manager import SUBJECTS, calculate_average, calculate_grade, weak_subjects

BASE_DIR = Path(__file__).resolve().parent
REPORT_DIR = BASE_DIR / "reports"


def _header(story, title, styles):
    story.append(Paragraph("STUDENT PERFORMANCE ANALYSIS SYSTEM", styles["Title"]))
    story.append(Paragraph(title, styles["Heading2"]))
    story.append(Paragraph("Generated: " + datetime.now().strftime("%d-%m-%Y %I:%M %p"), styles["Normal"]))
    story.append(Spacer(1, 8 * mm))


def _table_style(table):
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#172554")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), .4, colors.HexColor("#CBD5E1")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F1F5F9")]),
        ("PADDING", (0, 0), (-1, -1), 7),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))


def generate_student_report(student):
    REPORT_DIR.mkdir(exist_ok=True)
    safe_id = "".join(c for c in str(student["student_id"]) if c.isalnum() or c in "-_")
    path = REPORT_DIR / f"student_report_{safe_id}.pdf"
    styles = getSampleStyleSheet()
    story = []
    _header(story, "Individual Student Report", styles)
    story.append(Paragraph(f"<b>Student ID:</b> {escape(str(student['student_id']))}", styles["Normal"]))
    story.append(Paragraph(f"<b>Name:</b> {escape(str(student['name']))}", styles["Normal"]))
    story.append(Spacer(1, 6 * mm))
    rows = [["Subject", "Marks"]] + [[s, f"{float(student[s]):.2f}"] for s in SUBJECTS]
    avg = calculate_average(student)
    rows += [["Overall Average", f"{avg:.2f}%"], ["Grade", calculate_grade(avg)],
             ["Weak Subjects", ", ".join(weak_subjects(student)) or "None"]]
    table = Table(rows, colWidths=[80 * mm, 75 * mm])
    _table_style(table)
    story.append(table)
    story.append(Spacer(1, 8 * mm))
    story.append(Paragraph("Grade scale: A ≥ 90, B ≥ 80, C ≥ 70, D ≥ 60, otherwise F. Marks below 40 are flagged as weak subjects.", styles["BodyText"]))
    SimpleDocTemplate(str(path), pagesize=A4).build(story)
    return path


def generate_class_report(students):
    if not students:
        raise ValueError("No student records.")
    REPORT_DIR.mkdir(exist_ok=True)
    path = REPORT_DIR / "class_performance_report.pdf"
    styles = getSampleStyleSheet()
    story = []
    _header(story, "Class Performance Report", styles)
    avg = sum(calculate_average(s) for s in students) / len(students)
    topper = max(students, key=calculate_average)
    story.append(Paragraph(f"<b>Total students:</b> {len(students)}", styles["Normal"]))
    story.append(Paragraph(f"<b>Class average:</b> {avg:.2f}%", styles["Normal"]))
    story.append(Paragraph(f"<b>Top performer:</b> {escape(topper['name'])}", styles["Normal"]))
    story.append(Spacer(1, 6 * mm))
    ranked = sorted(students, key=calculate_average, reverse=True)
    rows = [["Rank", "Student ID", "Name", "Average", "Grade"]]
    for rank, student in enumerate(ranked, 1):
        mark_avg = calculate_average(student)
        rows.append([str(rank), student["student_id"], student["name"], f"{mark_avg:.2f}%", calculate_grade(mark_avg)])
    table = Table(rows, repeatRows=1, colWidths=[15*mm, 40*mm, 75*mm, 30*mm, 20*mm])
    _table_style(table)
    story.append(table)
    SimpleDocTemplate(str(path), pagesize=landscape(A4)).build(story)
    return path
