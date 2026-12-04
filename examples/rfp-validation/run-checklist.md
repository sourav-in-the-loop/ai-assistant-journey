# RFP Validation Run Checklist

> READY FOR SANITIZED TEST FILES

## Before the run
- [ ] Confirm the file is sanitized and contains no customer secrets or personal data.
- [ ] Record file type, size, page/sheet count, and whether the PDF is scanned.
- [ ] Record expected requirement count and known IDs.
- [ ] Mark tables, merged cells, nested bullets, thresholds, negations and compound clauses.
- [ ] Select a test case from the validation matrix.

## During the run
- [ ] Capture extraction warnings and parser errors.
- [ ] Compare candidate requirements against the original source manually.
- [ ] Check source locators where supported.
- [ ] Review normalized wording for lost negation, units, thresholds or version scope.
- [ ] Review evidence excerpts and source IDs.
- [ ] Inspect every Unclear and Absent verdict.
- [ ] Export and open the Excel report.

## After the run
- [ ] Run scripts/validate_rfp_workbook.py against the generated workbook.
- [ ] Record failed checks with a sanitized example.
- [ ] Have a domain reviewer adjudicate extraction and verdict correctness.
- [ ] Record results by file type; do not combine scanned and text PDF results.
- [ ] Do not report precision, recall or accuracy until a labeled expected set and scoring procedure exist.

## Run record

| Field | Value |
|---|---|
| Test case ID | Not run |
| Input format | Not run |
| Sanitized filename | Not run |
| Parser/backend version | Not run |
| Expected requirements | Not run |
| Extracted requirements | Not run |
| Workbook validation | Not run |
| Reviewer | Not run |
| Defects / notes | Not run |
