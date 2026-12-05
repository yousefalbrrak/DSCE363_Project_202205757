import csv
import sys

HEADERS = ["student_id", "name", "email", "phone", "department", "grade"]


def read_students(input_path):
    with open(input_path, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        found = reader.fieldnames or []
        missing = [h for h in HEADERS if h not in found]
        extra = [h for h in found if h not in HEADERS]

        if missing or extra:
            message = "Invalid CSV headers."
            if missing:
                message += " Missing: " + ", ".join(missing) + "."
            if extra:
                message += " Unexpected: " + ", ".join(extra) + "."
            raise ValueError(message)

        return list(reader)


def mask_record(record, row_number):
    counter = f"{row_number:03d}"

    return {
        "student_id": "STU" + counter,
        "name": "Student_" + counter,
        "email": "hidden@example.com",
        "phone": "REDACTED",
        "department": record["department"] or "",
        "grade": record["grade"] or ""
    }


def write_students(output_path, records):
    with open(output_path, "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=HEADERS)
        writer.writeheader()
        writer.writerows(records)


def main():
    try:
        students = read_students("students.csv")

        masked = []

        for number, student in enumerate(students, start=1):
            masked.append(mask_record(student, number))

        write_students("students_masked.csv", masked)

        print("Records processed:", len(masked))
        print("Output file: students_masked.csv")
        print("Data masking completed successfully.")

    except FileNotFoundError:
        print("ERROR: students.csv was not found.")
        sys.exit(1)

    except ValueError as error:
        print("ERROR:", error)
        sys.exit(1)

    except OSError as error:
        print("File error:", error)
        sys.exit(1)


if __name__ == "__main__":
    main()
