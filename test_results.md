# Test Results — Student Data Masking Tool

**Course:** DSCE-363 Data Privacy and Security
**Student:** Yousef Mataq (202205757)
**Environment:** Windows 11, Python 3 (Anaconda distribution, built-in modules only), run from
VS Code (Code Runner: `C:\Users\Mi404\anaconda3\python.exe -u main.py`). Equivalent command: `python main.py`.
**Test date:** 2026-11-11

All tests below were actually run on my own computer. For every failure test, the real
`students.csv` was first renamed to `students_backup.csv`, a temporary test `students.csv` was
created, any old `students_masked.csv` was deleted first (so an old file could not be mistaken for
new output), and afterwards the test file was deleted and the original `students.csv` restored.
A final normal run regenerated the submitted 10-record `students_masked.csv`.

## Summary

| # | Test | Input / setup | Expected result | Actual result | Pass/Fail |
|---|------|---------------|-----------------|---------------|-----------|
| 1 | Normal dataset | `students.csv` with 10 fictional records; ran `python main.py` | 10 output records; all four identifying fields replaced | Printed `Records processed: 10`; `students_masked.csv` has 10 data rows `STU001…STU010`, `Student_001…Student_010`, every email `hidden@example.com`, every phone `REDACTED` | **Pass** |
| 2 | Data preservation | Opened `students.csv` and `students_masked.csv` side by side and compared `department` and `grade` of every row; checked the original file after the run | Values unchanged; original input unchanged | All 10 rows matched (department and grade identical); `students.csv` size and modification time unchanged after running (see screenshot 02) | **Pass** |
| 3 | Missing file | Old output deleted; `students.csv` temporarily renamed to `students_backup.csv` | Clear message; no newly generated output | `ERROR: Input file 'students.csv' was not found. Place 'students.csv' in the same folder as main.py and run again.` / `No output file was created.` — exit code 1, no traceback, no `students_masked.csv` in folder | **Pass** |
| 4 | Invalid header | Old output deleted; test copy with the `email` column removed (header `student_id,name,phone,department,grade`) | Clear validation message; no newly generated output | `ERROR: Invalid header in 'students.csv' - missing column(s): email. Required header: student_id,name,email,phone,department,grade` / `No output file was created.` — exit code 1, no output file | **Pass** |
| 5 | Blank fields | Test copy with 4 rows: one complete row; one row with every field empty except `student_id`; one row with empty `student_id` and `department`; one row with empty `email` and `grade` | Replacement rules followed; empty retained fields remain empty | `Records processed: 4`. Every row still got `STU00n`, `Student_00n`, `hidden@example.com`, `REDACTED`; empty department/grade stayed empty (see output below) | **Pass** |
| 6 | Header-only input | Test copy containing only the header line | Output contains header only; processed count is zero | `Records processed: 0`; `students_masked.csv` contains only `student_id,name,email,phone,department,grade` | **Pass** |

## Details

### Test 1 — Normal dataset (console output)
```
Student Data Masking Tool (DSCE-363)
Input file : students.csv
Records processed: 10
Masked output written to: students_masked.csv
Done. The original input file was not modified.
```
Output file:
```
student_id,name,email,phone,department,grade
STU001,Student_001,hidden@example.com,REDACTED,Data Science,85
STU002,Student_002,hidden@example.com,REDACTED,Computer Science,90
STU003,Student_003,hidden@example.com,REDACTED,Data Science,78
STU004,Student_004,hidden@example.com,REDACTED,Information Systems,88
STU005,Student_005,hidden@example.com,REDACTED,Computer Science,72
STU006,Student_006,hidden@example.com,REDACTED,Data Science,95
STU007,Student_007,hidden@example.com,REDACTED,Software Engineering,81
STU008,Student_008,hidden@example.com,REDACTED,Information Systems,67
STU009,Student_009,hidden@example.com,REDACTED,Computer Science,93
STU010,Student_010,hidden@example.com,REDACTED,Software Engineering,76
```

### Test 2 — Data preservation
| Row | Input department, grade | Output department, grade | Match |
|-----|-------------------------|--------------------------|-------|
| 1 | Data Science, 85 | Data Science, 85 | Yes |
| 2 | Computer Science, 90 | Computer Science, 90 | Yes |
| 3 | Data Science, 78 | Data Science, 78 | Yes |
| 4 | Information Systems, 88 | Information Systems, 88 | Yes |
| 5 | Computer Science, 72 | Computer Science, 72 | Yes |
| 6 | Data Science, 95 | Data Science, 95 | Yes |
| 7 | Software Engineering, 81 | Software Engineering, 81 | Yes |
| 8 | Information Systems, 67 | Information Systems, 67 | Yes |
| 9 | Computer Science, 93 | Computer Science, 93 | Yes |
| 10 | Software Engineering, 76 | Software Engineering, 76 | Yes |

The original `students.csv` kept the same size (797 bytes) and modification time after every run.

### Test 3 — Missing file
```
Student Data Masking Tool (DSCE-363)
Input file : students.csv
ERROR: Input file 'students.csv' was not found. Place 'students.csv' in the same folder as main.py and run again.
No output file was created.
```
Folder contents after the run: `main.py`, `README.md`, `students_backup.csv`, `test_results.md`,
`screenshots/` — no `students_masked.csv` (see screenshot 03).

### Test 4 — Invalid header
Test input (first two lines):
```
student_id,name,phone,department,grade
D001,Sample Learner A,0000000001,Data Science,85
```
Program output:
```
ERROR: Invalid header in 'students.csv' - missing column(s): email. Required header: student_id,name,email,phone,department,grade
No output file was created.
```
No `students_masked.csv` appeared in the folder after the run.

### Test 5 — Blank fields
Test input:
```
student_id,name,email,phone,department,grade
D001,Sample Learner A,learner.a@example.com,0000000001,Data Science,85
D002,,,,,
,Sample Learner C,learner.c@example.com,0000000003,,78
D004,Sample Learner D,,0000000004,Information Systems,
```
Output:
```
student_id,name,email,phone,department,grade
STU001,Student_001,hidden@example.com,REDACTED,Data Science,85
STU002,Student_002,hidden@example.com,REDACTED,,
STU003,Student_003,hidden@example.com,REDACTED,,78
STU004,Student_004,hidden@example.com,REDACTED,Information Systems,
```

### Test 6 — Header-only input
```
Records processed: 0
Masked output written to: students_masked.csv
```
Output file contains only: `student_id,name,email,phone,department,grade`

## Additional checks (not required, run during development)
| Check | Result |
|-------|--------|
| Extra column `address` added to input | `ERROR: Invalid header ... unexpected column(s): address` — no output created (unexpected columns are never copied) |
| Same input and output path (`python main.py students.csv ./students.csv`) | `ERROR: The input and output paths refer to the same file...` — original not touched |

## Screenshots
All three were taken on my own computer in VS Code:
- `screenshots/01_successful_run.png` — successful run (`Records processed: 10`, exit code 0)
- `screenshots/02_input_vs_masked_output.png` — original input and masked output side by side
- `screenshots/03_missing_file_error_test.png` — missing-file error test (exit code 1, no output file)
