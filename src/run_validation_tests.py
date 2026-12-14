
#!/usr/bin/env python3
"""Run all Task 1 validation scenarios and generate evidence."""

import csv
import tempfile
from pathlib import Path
from validate_input import validate

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "inputs" / "practice-data.csv"
EVIDENCE = ROOT / "evidence"
OUTPUTS = ROOT / "outputs"

EVIDENCE.mkdir(exist_ok=True)
OUTPUTS.mkdir(exist_ok=True)

# Load original supplied dataset
with INPUT.open(newline="", encoding="utf-8-sig") as handle:
    reader = csv.DictReader(handle)
    fields = reader.fieldnames
    rows = list(reader)

if fields is None:
    raise SystemExit("Supplied input has no CSV header.")

results = []

# --------------------------------------------------
# T01: Normal input
# --------------------------------------------------

errors = validate(INPUT)
observed = f"{len(rows)} data rows checked; {len(errors)} validation errors."
passed = len(rows) == 24 and not errors

(EVIDENCE / "T01-normal-input.txt").write_text(
    "TEST T01 - NORMAL INPUT\n"
    "Input: inputs/practice-data.csv\n"
    f"Rows: {len(rows)}\n"
    f"Columns: {', '.join(fields)}\n"
    f"Observed: {observed}\n"
    f"Result: {'PASS' if passed else 'FAIL'}\n",
    encoding="utf-8",
)

results.append([
    "T01",
    "Normal input",
    "24 rows pass all documented validation rules",
    observed,
    "PASS" if passed else "FAIL",
    "evidence/T01-normal-input.txt"
])

# --------------------------------------------------
# T02-A: Empty input
# --------------------------------------------------

with tempfile.TemporaryDirectory() as temp_dir:
    empty_path = Path(temp_dir) / "empty-input.csv"

    with empty_path.open("w", newline="", encoding="utf-8") as handle:
        csv.writer(handle).writerow(fields)

    empty_errors = validate(empty_path)

empty_observed = (
    "; ".join(empty_errors)
    if empty_errors
    else "No validation error returned."
)

empty_passed = empty_errors == [
    "Input contains no data rows."
]

# --------------------------------------------------
# T02-B: Missing required column
# --------------------------------------------------

with tempfile.TemporaryDirectory() as temp_dir:
    missing_path = Path(temp_dir) / "missing-column.csv"

    reduced_fields = [
        field for field in fields if field != "unit_cost"
    ]

    with missing_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=reduced_fields
        )
        writer.writeheader()
        writer.writerow({
            field: rows[0][field]
            for field in reduced_fields
        })

    missing_errors = validate(missing_path)

missing_observed = (
    "; ".join(missing_errors)
    if missing_errors
    else "No validation error returned."
)

missing_passed = missing_errors == [
    "Missing required columns: unit_cost"
]

# Overall T02 evidence
t02_passed = empty_passed and missing_passed

(EVIDENCE / "T02-empty-input.txt").write_text(
    "TEST T02 - MISSING OR EMPTY INPUT\n\n"
    "T02-A: Empty dataset\n"
    "Fixture: Temporary header-only CSV; deleted after test.\n"
    f"Observed: {empty_observed}\n"
    f"Result: {'PASS' if empty_passed else 'FAIL'}\n\n"
    "T02-B: Missing required column\n"
    "Fixture: Temporary CSV without unit_cost; deleted after test.\n"
    f"Observed: {missing_observed}\n"
    f"Result: {'PASS' if missing_passed else 'FAIL'}\n\n"
    f"Overall T02: {'PASS' if t02_passed else 'FAIL'}\n",
    encoding="utf-8",
)

results.append([
    "T02",
    "Missing or empty input",
    "Reject empty datasets and missing required columns",
    f"Empty: {empty_observed}; Missing column: {missing_observed}",
    "PASS" if t02_passed else "FAIL",
    "evidence/T02-empty-input.txt"
])

# --------------------------------------------------
# T03: Constraint violations
# --------------------------------------------------

mutated = [dict(row) for row in rows]

mutated[0]["requests"] = "-1"
mutated[1]["component"] = "database"

with tempfile.TemporaryDirectory() as temp_dir:
    invalid_path = Path(temp_dir) / "constraint-violation.csv"

    with invalid_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=fields
        )
        writer.writeheader()
        writer.writerows(mutated)

    errors = validate(invalid_path)

observed = "; ".join(errors)

passed = (
    "Row 2: 'requests' must be non-negative." in errors
    and "Row 3: unsupported component 'database'." in errors
)

(EVIDENCE / "T03-constraint-violation.txt").write_text(
    "TEST T03 - CONSTRAINT VIOLATION\n"
    "Fixture: Temporary modified copy; original input unchanged.\n"
    "Mutation 1: requests = -1 in first data record.\n"
    "Mutation 2: component = database in second data record.\n"
    f"Observed: {observed}\n"
    f"Result: {'PASS' if passed else 'FAIL'}\n",
    encoding="utf-8",
)

results.append([
    "T03",
    "Constraint violation",
    "Reject negative requests and unsupported component values",
    observed,
    "PASS" if passed else "FAIL",
    "evidence/T03-constraint-violation.txt"
])

# --------------------------------------------------
# Save completed validation results
# --------------------------------------------------

with (OUTPUTS / "validation-results.csv").open(
    "w",
    newline="",
    encoding="utf-8"
) as handle:

    writer = csv.writer(handle)

    writer.writerow([
        "test_id",
        "test_case",
        "expected",
        "observed",
        "pass_fail",
        "evidence"
    ])

    writer.writerows(results)

# --------------------------------------------------
# Final test summary
# --------------------------------------------------

if not all(row[4] == "PASS" for row in results):
    raise SystemExit(
        "One or more validation scenarios failed. "
        "Inspect the evidence files."
    )

print("VALIDATION TEST SUITE PASSED: 3/3")

for row in results:
    print(f"{row[0]}: {row[4]} - {row[3]}")
