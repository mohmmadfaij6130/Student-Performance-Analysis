import csv
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
CSV_FILE = DATA_DIR / "students.csv"

SUBJECTS = ["Python", "Mathematics", "Physics", "English", "Electronics"]
FIELDS = ["student_id", "name"] + SUBJECTS
WEAK_THRESHOLD = 40


def initialize_file():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not CSV_FILE.exists():
        with CSV_FILE.open("w", newline="", encoding="utf-8") as f:
            csv.DictWriter(f, fieldnames=FIELDS).writeheader()


def load_students():
    initialize_file()
    students = []
    with CSV_FILE.open("r", newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames:
            return []
        missing = [field for field in FIELDS if field not in reader.fieldnames]
        if missing:
            raise ValueError("CSV columns missing: " + ", ".join(missing))
        for row in reader:
            if not row.get("student_id") or not row.get("name"):
                continue
            item = {"student_id": row["student_id"].strip(), "name": row["name"].strip()}
            for subject in SUBJECTS:
                item[subject] = float(row[subject] or 0)
            students.append(item)
    return students


def save_students(students):
    initialize_file()
    temp_file = CSV_FILE.with_suffix(".tmp")
    with temp_file.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        for student in students:
            row = {"student_id": student["student_id"], "name": student["name"]}
            row.update({s: float(student[s]) for s in SUBJECTS})
            writer.writerow(row)
    temp_file.replace(CSV_FILE)


def add_student_record(student):
    if not student.get("student_id", "").strip() or not student.get("name", "").strip():
        raise ValueError("Student ID aur name dono required hain.")
    students = load_students()
    if any(s["student_id"].casefold() == student["student_id"].casefold() for s in students):
        raise FileExistsError("Ye Student ID pehle se maujood hai.")
    students.append(student)
    save_students(students)


def update_student_record(student_id, updated):
    students = load_students()
    for index, student in enumerate(students):
        if student["student_id"] == student_id:
            students[index] = updated
            save_students(students)
            return True
    return False


def delete_student_record(student_id):
    students = load_students()
    remaining = [s for s in students if s["student_id"] != student_id]
    if len(remaining) == len(students):
        return False
    save_students(remaining)
    return True


def find_student(students, student_id):
    return next((s for s in students if s["student_id"] == student_id), None)


def calculate_average(student):
    return sum(float(student[s]) for s in SUBJECTS) / len(SUBJECTS)


def calculate_grade(average):
    if average >= 90: return "A"
    if average >= 80: return "B"
    if average >= 70: return "C"
    if average >= 60: return "D"
    return "F"


def weak_subjects(student):
    return [s for s in SUBJECTS if float(student[s]) < WEAK_THRESHOLD]


def subject_averages(students):
    if not students:
        return {subject: 0 for subject in SUBJECTS}
    return {subject: round(sum(float(s[subject]) for s in students) / len(students), 2)
            for subject in SUBJECTS}
