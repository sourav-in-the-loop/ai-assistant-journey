# RFP File-Format Validation Matrix

> TEST DESIGN — SYNTHETIC INPUTS ONLY. This is a test plan, not evidence that the live parser has passed.

| ID | Input | Scenario | Expected behaviour | Severity |
|---|---|---|---|---|
| PDF-01 | Text PDF | Numbered requirements | Preserve wording, order and page locator | High |
| PDF-02 | Scanned PDF | Image-only pages | OCR path or explicit extraction error; never silent success | High |
| PDF-03 | PDF | Multi-column layout | Do not join unrelated columns | High |
| PDF-04 | PDF | Repeated headers/footers | Remove noise without deleting requirement text | Medium |
| PDF-05 | PDF | Table-based requirements | Preserve row/column association and IDs | High |
| DOCX-01 | DOCX | Heading and numbered list | Preserve heading context and list order | High |
| DOCX-02 | DOCX | Tables with merged cells | Preserve row context or flag ambiguity | High |
| DOCX-03 | DOCX | Nested bullets and bold labels | Keep labels attached to their clauses | Medium |
| XLSX-01 | XLSX | ID, text and priority columns | Map each row to one stable requirement | High |
| XLSX-02 | XLSX | Multiple worksheets | Process intended sheets or report skipped sheets | High |
| XLSX-03 | XLSX | Hidden rows and blank separators | Apply documented inclusion rules | Medium |
| XLSX-04 | XLSX | Formula without cached value | Flag unavailable value; do not invent result | Medium |
| XING-01 | Any | Duplicate requirement text | Deduplicate cautiously and retain all source locations | Medium |
| XING-02 | Any | Compound obligations | Split into atomic requirements while retaining parent linkage | High |
| XING-03 | Any | Negation, threshold, version, standard, time limit | Preserve operators, values, units and negation | Critical |
| XING-04 | Any | Conflicting sections | Retain both and flag for reviewer | High |
| XING-05 | Any | No candidate requirements | Clear warning/error; no fabricated rows | High |
| XING-06 | Any | Malformed, encrypted, oversized or unsupported file | Fail safely with useful error | High |

## Expected-output checklist

### Extraction
- [ ] Filename and file type recorded.
- [ ] Candidate requirements retain page, paragraph, sheet/row or equivalent locator where supported.
- [ ] Requirement IDs and priority labels are preserved.
- [ ] Negation, thresholds, units, versions, standards and modal verbs remain unchanged.
- [ ] Compound requirements split only when independently assessable.
- [ ] Deduplication preserves distinct scope and source locations.
- [ ] OCR/parser failure is visible; empty output is not reported as success.

### Assessment and evidence
- [ ] Stable requirement ID and normalized wording for each record.
- [ ] Verdict is Present, Partial, Absent or Unclear.
- [ ] Absent requires affirmative evidence of non-support; missing documentation maps to Unclear.
- [ ] Each verdict has evidence references or an explicit no-evidence reason.
- [ ] Confidence describes evidence assessment, not capability probability.
- [ ] Mandatory and preferred gaps are counted separately.
- [ ] Reviewer action exists for unresolved/high-risk requirements.
- [ ] Draft and human-review status are visible.

### Excel output
- [ ] Workbook opens without repair warnings.
- [ ] Requirements sheet and configured columns exist.
- [ ] IDs are unique and match extracted records.
- [ ] Verdict vocabulary is consistent and summary counts reconcile.
- [ ] Evidence and reviewer-action cells are populated.
- [ ] No customer data, debug prompts, credentials or internal paths leak.
- [ ] Long evidence is not silently truncated.
- [ ] Filters, frozen header row, readable widths and text wrapping are applied where appropriate.

## Acceptance rule

A case passes only when extraction and downstream report behaviour both match expectations. A structurally valid workbook does not prove requirement completeness or verdict correctness. Human review remains mandatory for contractual or customer-facing use.

## Run the workbook checker

Install openpyxl, then run:

    python -m pip install openpyxl
    python scripts/validate_rfp_workbook.py path/to/generated-report.xlsx --expected examples/rfp-traceability-report.json --config examples/rfp-validation/excel-check.config.json --output artifacts/rfp-workbook-validation.json

The included config expects a Requirements sheet with Requirement ID, Priority, Verdict, Evidence / Source, and Reviewer Action columns. Change the config to match the actual export contract. The expected JSON is a fictional fixture; use a matching sanitized expected report for real files.
