#!/usr/bin/env python3
"""Validate a generated RFP Excel workbook against a JSON traceability report.

Requires: pip install openpyxl
This checks workbook structure and fixture consistency; it does not approve a bid.
"""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
from typing import Any

try:
    from openpyxl import load_workbook
except ImportError:
    print("ERROR: openpyxl is required. Install with: python -m pip install openpyxl", file=sys.stderr)
    raise SystemExit(2)

def norm(value: Any) -> str:
    return " ".join(str(value or "").strip().casefold().split())

def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path)
    parser.add_argument("--expected", type=Path, default=Path("examples/rfp-traceability-report.json"))
    parser.add_argument("--config", type=Path, default=Path("examples/rfp-validation/excel-check.config.json"))
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    config, expected = load_json(args.config), load_json(args.expected)
    checks = []

    def check(name: str, passed: bool, detail: str) -> None:
        checks.append({"check": name, "passed": bool(passed), "detail": detail})
        print(f"{'PASS' if passed else 'FAIL'} {name}: {detail}")

    if not args.workbook.exists():
        print(f"ERROR: workbook not found: {args.workbook}", file=sys.stderr)
        return 2
    workbook = load_workbook(args.workbook, read_only=True, data_only=True)
    sheet_name = config["sheet_name"]
    check("required_sheet_exists", sheet_name in workbook.sheetnames,
          f"Expected '{sheet_name}'; found {workbook.sheetnames}")
    if sheet_name not in workbook.sheetnames:
        workbook.close()
        return 1
    rows = workbook[sheet_name].iter_rows(values_only=True)
    headers = [str(v).strip() if v is not None else "" for v in (next(rows, None) or [])]
    header_map = {norm(v): i for i, v in enumerate(headers) if v}
    required = config["columns"]
    missing = [field for field, column in required.items() if norm(column) not in header_map]
    check("required_columns_present", not missing,
          "Missing columns: " + ", ".join(missing) if missing else "All configured columns are present")
    if missing:
        workbook.close()
        return 1
    records = []
    for row in rows:
        if not row or all(v is None or str(v).strip() == "" for v in row):
            continue
        records.append({field: row[header_map[norm(column)]] if header_map[norm(column)] < len(row) else None
                        for field, column in required.items()})
    workbook.close()

    expected_by_id = {r["requirement_id"]: r for r in expected["requirements"]}
    actual_by_id, duplicates = {}, []
    for record in records:
        rid = str(record.get("requirement_id") or "").strip()
        if rid:
            if rid in actual_by_id:
                duplicates.append(rid)
            actual_by_id[rid] = record
    expected_ids, actual_ids = set(expected_by_id), set(actual_by_id)
    check("no_duplicate_requirement_ids", not duplicates, f"Duplicates: {sorted(set(duplicates))}" if duplicates else "No duplicate IDs")
    check("all_expected_requirements_present", expected_ids.issubset(actual_ids),
          f"Missing: {sorted(expected_ids - actual_ids)}" if expected_ids - actual_ids else f"All {len(expected_ids)} expected IDs present")
    check("no_unexpected_requirement_ids", actual_ids.issubset(expected_ids),
          f"Unexpected: {sorted(actual_ids - expected_ids)}" if actual_ids - expected_ids else "No unexpected IDs")

    allowed = {str(v).casefold() for v in config["allowed_verdicts"]}
    invalid, mismatch, no_action, no_evidence = [], [], [], []
    for rid, row in actual_by_id.items():
        verdict = str(row.get("verdict") or "").strip()
        if verdict.casefold() not in allowed:
            invalid.append((rid, verdict))
        if rid in expected_by_id and verdict.casefold() != expected_by_id[rid]["verdict"].casefold():
            mismatch.append((rid, expected_by_id[rid]["verdict"], verdict))
        if not str(row.get("reviewer_action") or "").strip():
            no_action.append(rid)
        if not str(row.get("evidence") or "").strip():
            no_evidence.append(rid)
    check("verdicts_in_allowed_vocabulary", not invalid, f"Invalid: {invalid}" if invalid else "All verdicts valid")
    check("verdicts_match_expected_fixture", not mismatch, f"Mismatches: {mismatch}" if mismatch else "All fixture verdicts match")
    check("reviewer_action_populated", not no_action, f"Missing: {no_action}" if no_action else "All rows have reviewer actions")
    check("evidence_populated", not no_evidence, f"Missing: {no_evidence}" if no_evidence else "All rows have evidence references")

    summary = {"expected_requirement_count": len(expected_ids), "actual_requirement_count": len(actual_ids),
               "checks_passed": sum(c["passed"] for c in checks), "checks_failed": sum(not c["passed"] for c in checks)}
    report = {"workbook": str(args.workbook), "expected_fixture": str(args.expected), "summary": summary,
              "checks": checks, "warning": "Structural and fixture comparison only; not proof of extraction completeness, source truth, model quality, or bid suitability."}
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0 if summary["checks_failed"] == 0 else 1

if __name__ == "__main__":
    raise SystemExit(main())
