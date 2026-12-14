#!/usr/bin/env python3
"""Re-run all three Task 1 validation scenarios and write evidence/results."""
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

with INPUT.open(newline="", encoding="utf-8-sig") as handle:
    reader = csv.DictReader(handle)
    fields = reader.fieldnames
    rows = list(reader)

if fields is None:
    raise SystemExit("Supplied input has no CSV header; cannot run tests.")

results = []

# T01: supplied normal dataset
errors = validate(INPUT)
observed = f"{len(rows)} data rows checked; {len(errors)} validation errors."
passed = len(rows) == 24 and not errors
(EVIDENCE / "T01-normal-input.txt").write_text(
    "TEST T01 — NORMAL INPUT\n"
    f"Input: inputs/practice-data.csv\nRows: {len(rows)}\n"
    f"Columns: {', '.join(fields)}\n"
    f"Observed: {observed}\n"
    f"Result: {'PASS' if passed else 'FAIL'}\n",
    encoding="utf-8",
)
results.append(["T01", "Normal input", "24 rows pass all documented validation rules", observed,
                "PASS" if passed else "FAIL", "evidence/T01-normal-input.txt"])

# T02: header-only empty input; temporary file is deleted after the test.
with tempfile.TemporaryDirectory() as temp_dir:
    empty_path = Path(temp_dir) / "empty-input.csv"
    with empty_path.open("w", newline="", encoding="utf-8") as handle:
        csv.writer(handle).writerow(fields)
    errors = validate(empty_path)
    observed = "; ".join(errors) if errors else "No validation error returned."
    passed = errors == ["Input contains no data rows."]
(EVIDENCE / "T02-empty-input.txt").write_text(
    "TEST T02 — EMPTY INPUT\n"
    "Test fixture: temporary header-only CSV (deleted after test)\n"
    f"Observed: {observed}\n"
    f"Result: {'PASS' if passed else 'FAIL'}\n",
    encoding="utf-8",
)
results.append(["T02", "Empty input", "Reject header-only input with an explicit empty-data error",
                observed, "PASS" if passed else "FAIL", "evidence/T02-empty-input.txt"])

# T03: temporary copy with two documented-constraint violations.
mutated = [dict(row) for row in rows]
mutated[0]["requests"] = "-1"       # CSV line 2 (first data row)
mutated[1]["component"] = "database" # CSV line 3 (second data row)
with tempfile.TemporaryDirectory() as temp_dir:
    invalid_path = Path(temp_dir) / "constraint-violation.csv"
    with invalid_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(mutated)
    errors = validate(invalid_path)
    observed = "; ".join(errors)
    passed = (
        "Row 2: 'requests' must be non-negative." in errors
        and "Row 3: unsupported component 'database'." in errors
    )
(EVIDENCE / "T03-constraint-violation.txt").write_text(
    "TEST T03 — CONSTRAINT VIOLATION\n"
    "Test fixture: temporary copy of supplied data; original input was not modified.\n"
    "Mutation 1: first data record (CSV line 2), requests = -1.\n"
    "Mutation 2: second data record (CSV line 3), component = database.\n"
    f"Observed: {observed}\n"
    f"Result: {'PASS' if passed else 'FAIL'} — invalid values are rejected.\n",
    encoding="utf-8",
)
results.append(["T03", "Constraint violation",
                "Reject negative requests and unsupported component values",
                observed, "PASS" if passed else "FAIL",
                "evidence/T03-constraint-violation.txt"])

with (OUTPUTS / "validation-results.csv").open("w", newline="", encoding="utf-8") as handle:
    writer = csv.writer(handle)
    writer.writerow(["test_id", "test_case", "expected", "observed", "pass_fail", "evidence"])
    writer.writerows(results)

if not all(row[4] == "PASS" for row in results):
    raise SystemExit("One or more validation scenarios failed; inspect evidence and results.")
print("VALIDATION TEST SUITE PASSED: 3/3")
for row in results:
    print(f"{row[0]}: {row[4]} — {row[3]}")
