#!/usr/bin/env python3
"""Validate the supplied fictional SWYNEX practice dataset without changing the source."""
import argparse
import csv
from pathlib import Path

REQUIRED = ["component", "environment", "requests", "storage_gb", "unit_cost"]
ALLOWED_COMPONENTS = {"compute", "storage", "network"}
ALLOWED_ENVIRONMENTS = {"local", "preview"}

def validate(path: Path):
    errors = []
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            return ["Input has no header."]
        missing = [field for field in REQUIRED if field not in reader.fieldnames]
        if missing:
            return ["Missing required columns: " + ", ".join(missing)]
        rows = list(reader)
    if not rows:
        return ["Input contains no data rows."]
    for row_number, row in enumerate(rows, start=2):
        for field in REQUIRED:
            if row.get(field, "").strip() == "":
                errors.append(f"Row {row_number}: missing value in '{field}'.")
        component = row.get("component", "").strip()
        environment = row.get("environment", "").strip()
        if component and component not in ALLOWED_COMPONENTS:
            errors.append(f"Row {row_number}: unsupported component '{component}'.")
        if environment and environment not in ALLOWED_ENVIRONMENTS:
            errors.append(f"Row {row_number}: unsupported environment '{environment}'.")
        for field in ("requests", "storage_gb", "unit_cost"):
            value = row.get(field, "").strip()
            if not value:
                continue
            try:
                number = float(value)
            except ValueError:
                errors.append(f"Row {row_number}: '{field}' must be numeric.")
                continue
            if number < 0:
                errors.append(f"Row {row_number}: '{field}' must be non-negative.")
            if field in ("requests", "storage_gb") and not number.is_integer():
                errors.append(f"Row {row_number}: '{field}' must be a whole number.")
    return errors

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("csv_file", type=Path)
    args = parser.parse_args()
    errors = validate(args.csv_file)
    if errors:
        print("VALIDATION FAILED")
        for error in errors:
            print("- " + error)
        raise SystemExit(1)
    print("VALIDATION PASSED")
    print(f"Input: {args.csv_file}")
    print("All required fields and documented constraints passed.")
if __name__ == "__main__":
    main()
