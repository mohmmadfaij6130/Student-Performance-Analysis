from data_manager import load_students, SUBJECTS, calculate_average, calculate_grade, add_student_record

def main():
    print("Student Performance Analysis System")
    print("This project is primarily operated through the Flask website.")
    print("Run: python3 app.py")
    while True:
        choice = input("\n1. View student count\n2. List students\n3. Exit\nChoose: ").strip()
        students = load_students()
        if choice == "1":
            print("Total students:", len(students))
        elif choice == "2":
            for s in students:
                avg = calculate_average(s)
                print(s["student_id"], "-", s["name"], "|", round(avg, 2), "| Grade", calculate_grade(avg))
        elif choice == "3":
            break
        else:
            print("Invalid option.")

if __name__ == "__main__":
    main()
