"""
DSCE-363 Course Project - Student Data Masking Tool Using Python

Reads fictional student records from students.csv and writes a masked copy
to students_masked.csv. Only Python's built-in modules are used.

Masking rules (applied to every data row, counting from 1):
    student_id -> STU001, STU002, ...        (row-based label for this export only)
    name       -> Student_001, Student_002, ...
    email      -> hidden@example.com
    phone      -> REDACTED
    department -> copied unchanged (empty stays empty)
    grade      -> copied unchanged (empty stays empty)

Note: this is masking, NOT encryption, and it does not guarantee anonymity.

Usage:
    python main.py                       (reads students.csv, writes students_masked.csv)
    python main.py INPUT.csv OUTPUT.csv  (optional custom paths)
"""

import csv
import os
import sys

DEFAULT_INPUT = "students.csv"
DEFAULT_OUTPUT = "students_masked.csv"

# The six required columns, in the required output order.
REQUIRED_HEADERS = ["student_id", "name", "email", "phone", "department", "grade"]

MASKED_EMAIL = "hidden@example.com"
MASKED_PHONE = "REDACTED"


class InputValidationError(Exception):
    """Raised when the input CSV does not have the expected structure."""


def read_students(input_path):
    """Read and validate the CSV; return a list of dictionaries.

    Raises FileNotFoundError if the file does not exist and
    InputValidationError if the headers or row structure are invalid.
    """
    with open(input_path, encoding="utf-8", newline="") as csv_file:
        reader = csv.DictReader(csv_file)

        headers = reader.fieldnames
        if headers is None:
            raise InputValidationError(
                f"'{input_path}' is empty. Expected the header line: "
                + ",".join(REQUIRED_HEADERS)
            )

        # Remove stray spaces and a possible UTF-8 BOM (added by some editors).
        cleaned = [h.strip().lstrip("﻿") for h in headers]

        missing = [h for h in REQUIRED_HEADERS if h not in cleaned]
        extra = [h for h in cleaned if h not in REQUIRED_HEADERS]
        duplicates = sorted({h for h in cleaned if cleaned.count(h) > 1})

        problems = []
        if missing:
            problems.append("missing column(s): " + ", ".join(missing))
        if extra:
            problems.append("unexpected column(s): " + ", ".join(extra))
        if duplicates:
            problems.append("duplicate column(s): " + ", ".join(duplicates))
        if problems:
            raise InputValidationError(
                f"Invalid header in '{input_path}' - " + "; ".join(problems)
                + ". Required header: " + ",".join(REQUIRED_HEADERS)
            )

        # Use the cleaned names so later lookups match exactly.
        reader.fieldnames = cleaned

        records = []
        # Data starts on line 2 of the file (line 1 is the header).
        for line_number, row in enumerate(reader, start=2):
            if None in row:
                raise InputValidationError(
                    f"Line {line_number} of '{input_path}' has more values "
                    f"than the {len(REQUIRED_HEADERS)} columns in the header."
                )
            # A short row gives None for missing cells; treat them as empty.
            records.append({key: (value or "") for key, value in row.items()})

    return records


def mask_record(record, row_number):
    """Return a NEW dictionary containing the masked fields.

    The original record is not modified.
    """
    counter = f"{row_number:03d}"
    return {
        "student_id": "STU" + counter,
        "name": "Student_" + counter,
        "email": MASKED_EMAIL,
        "phone": MASKED_PHONE,
        "department": record.get("department", ""),
        "grade": record.get("grade", ""),
    }


def write_students(output_path, records):
    """Write the header and transformed records."""
    with open(output_path, "w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=REQUIRED_HEADERS)
        writer.writeheader()
        writer.writerows(records)


def same_file(path_a, path_b):
    """Return True if both paths refer to the same file on disk."""
    if os.path.exists(path_a) and os.path.exists(path_b):
        return os.path.samefile(path_a, path_b)
    return os.path.normcase(os.path.abspath(path_a)) == os.path.normcase(
        os.path.abspath(path_b)
    )


def main():
    """Coordinate reading, masking, writing, and status/error messages."""
    args = sys.argv[1:]
    if len(args) not in (0, 2):
        print("Usage: python main.py [INPUT.csv OUTPUT.csv]")
        sys.exit(2)
    input_path, output_path = (args if args else (DEFAULT_INPUT, DEFAULT_OUTPUT))

    print("Student Data Masking Tool (DSCE-363)")
    print(f"Input file : {input_path}")

    # Never overwrite the original input.
    if same_file(input_path, output_path):
        print("ERROR: The input and output paths refer to the same file. "
              "Choose a different output file so the original is not changed.")
        sys.exit(1)

    # Step 1: read and validate (no output file is created if this fails).
    try:
        students = read_students(input_path)
    except FileNotFoundError:
        print(f"ERROR: Input file '{input_path}' was not found. Place "
              f"'{DEFAULT_INPUT}' in the same folder as main.py and run again.")
        print("No output file was created.")
        sys.exit(1)
    except InputValidationError as error:
        print(f"ERROR: {error}")
        print("No output file was created.")
        sys.exit(1)
    except UnicodeDecodeError:
        print(f"ERROR: '{input_path}' is not valid UTF-8 text. "
              "Save it as CSV UTF-8 and run again.")
        print("No output file was created.")
        sys.exit(1)
    except (PermissionError, IsADirectoryError, csv.Error) as error:
        print(f"ERROR: Could not read '{input_path}': {error}")
        print("No output file was created.")
        sys.exit(1)

    # Step 2: mask every record (row numbers start at 1).
    masked = [mask_record(row, number) for number, row in enumerate(students, start=1)]

    # Step 3: write the masked copy to a different file.
    try:
        write_students(output_path, masked)
    except (PermissionError, IsADirectoryError, OSError) as error:
        print(f"ERROR: Could not write '{output_path}': {error}")
        print("If the file is open in Excel or another program, close it and try again.")
        sys.exit(1)

    # Status report - no original personal fields are printed.
    print(f"Records processed: {len(masked)}")
    print(f"Masked output written to: {output_path}")
    print("Done. The original input file was not modified.")


if __name__ == "__main__":
    main()
