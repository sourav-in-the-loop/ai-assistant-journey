# 04 — RFP Document Extraction and Analysis

## Objective

The architecture-level walkthrough is shown in the [RFP Analysis Engine](../rfp-analysis-engine.md). A historical UI capture records a 90-requirement spreadsheet being accepted and a first batch of 10 being queued. Because the source image exposes the uploaded filename, it is intentionally not embedded in the public gallery until a redacted capture is available. This intake message must not be interpreted as proof of completed analysis or verified report quality.

Accept an RFP file, extract its content according to file type, normalize the extracted text, and pass it to the shared AI agent for a structured first-pass analysis.

This is a decision-support workflow. It is not an automated legal, compliance, contractual or sales approval.

## Workflow diagram

```mermaid
flowchart TD
    A["RFP Upload Webhook"] --> B["File Type Router"]
    B -->|PDF| C["Extract PDF"]
    B -->|Image| D["Gemini OCR via HTTP Request"]
    D --> E["Format Image Text"]
    B -->|Spreadsheet| F["Extract Excel Text"]
    F --> G["Format Excel Text"]
    B -->|Unsupported| X["Unsupported file response"]
    C --> H["Merge Extracted Text"]
    E --> H
    G --> H
    H --> I["Prepare RFP Prompt"]
    I --> J["Chat AI Agent"]
    J --> K["RFP Analysis Result"]
    K --> L["Webhook Response"]
```

## File-type routing

| Input family | Node path | Output |
|---|---|---|
| PDF | Extract PDF | Extracted text, with pages joined |
| Image | Gemini OCR via HTTP Request → Format Image Text | OCR text normalized for downstream analysis |
| Spreadsheet | Extract Excel Text → Format Excel Text | Spreadsheet text normalized for downstream analysis |
| Unsupported | File Type Router fallback | Unsupported-format response |

The supplied TDD names PDF, image MIME types and spreadsheets as supported input families. It does not establish comprehensive support for every possible PDF/image/Excel encoding or layout.

## Node responsibilities

| Node | Responsibility |
|---|---|
| RFP Upload Webhook | Receives uploaded file and request metadata |
| File Type Router | Chooses the extraction path using MIME/file type |
| Extract PDF | Extracts PDF text and joins page output |
| Gemini OCR via HTTP Request | Sends image content to Gemini for OCR |
| Format Image Text | Normalizes OCR output |
| Extract Excel Text | Extracts spreadsheet content |
| Format Excel Text | Normalizes spreadsheet output |
| Merge Extracted Text | Combines branch output into a common payload |
| Prepare RFP Prompt | Builds analysis instructions and includes extracted content |
| Chat AI Agent | Generates the analysis using the shared model configuration |
| RFP Analysis Result | Shapes the result for the webhook response |
| Webhook Response | Returns the analysis to the caller |

## Analysis dimensions in the supplied prompt

1. **Summary:** summarize the RFP and highlight key points.
2. **Product matching:** map stated requirements to available product capabilities.
3. **Gaps:** identify unmet or unsupported requirements.
4. **Sales recommendation:** provide a first-pass recommendation based on the available evidence.
5. **Risk flags:** highlight SLA, compliance and data-residency considerations.

The prompt alone does not prove that every requirement is separately identified, assigned a stable requirement ID, cited to an exact source passage, or scored with calibrated confidence. Those capabilities require explicit schema design and evaluation.

## Recommended requirement-level output

A robust downstream representation should contain one record per atomic requirement:

| Field | Purpose |
|---|---|
| requirement_id | Stable identifier, e.g. RFP-001 |
| original_text | Verbatim requirement excerpt |
| normalized_requirement | Concise, atomic interpretation |
| status | Present / Partial / Absent / Unclear |
| evidence | Product documentation passage supporting the assessment |
| source_reference | Document/page/section/URL provenance |
| rationale | Why the evidence does or does not satisfy the requirement |
| confidence | Model confidence signal; not automatically a calibrated probability |
| reviewer_status | Pending / Approved / Rejected / Needs clarification |

This is a recommended contract, not a claim that the original n8n response already emitted all these fields.

## Important session detail

The supplied TDD says the RFP session identifier is generated from a timestamp and is not linked to the user's chat session. Treat RFP analysis as a separate job with a stable request/job ID. Do not assume it inherits the conversational memory context.

## Failure modes and controls

| Failure mode | Impact | Control |
|---|---|---|
| File extension and MIME type disagree | Wrong parser branch | Validate both; reject ambiguous uploads |
| Scanned PDF has no text layer | Empty extraction | Detect low extracted-text volume and route to OCR if supported |
| Image OCR is incomplete | Requirement omissions | Return extraction-quality warning and require review |
| Spreadsheet layout is flattened | Headers/columns lose meaning | Preserve sheet names, row/column coordinates and table headers |
| Large file exceeds request limits | Workflow failure or memory pressure | Enforce upload size/page limits and process asynchronously |
| Prompt injection inside RFP | Model may follow document instructions | Treat file content as untrusted quoted data |
| Model output is malformed | UI/report generation fails | Validate schema and return a safe error |
| Unsupported format | User may assume analysis occurred | Explicitly report unsupported format and accepted types |

## Validation plan

- Text-based PDF with numbered requirements.
- Scanned PDF or image with a known OCR benchmark.
- Spreadsheet with multiple sheets, merged cells and requirement tables.
- Unsupported file type.
- Empty/corrupt file.
- Compound requirement that must be split into atomic sub-requirements.
- Requirement with no supporting product evidence.
- Prompt-injection text embedded in a document.
- Long document near configured upload limits.

Measure extraction coverage separately from analysis quality. A correct model cannot assess requirements that the parser failed to extract.

## Security and publication boundary

The original workflow included a Gemini API credential in request configuration. Never publish the key or a full request URL containing it. Use a secret manager or n8n credential store, rotate any exposed credential, restrict upload size and file types, and avoid logging customer RFP contents. Public examples should use fictional documents only.

## Deterministic QA gate and reviewer approval

A useful n8n pattern separates model generation from deterministic validation: the model produces a draft, a Code node checks required structure and evidence rules, and only passing output proceeds to human approval.

Apply this to RFP analysis before presenting a result as sales/compliance-ready. Validate that every requirement has a stable ID, a supported status, a rationale, and evidence references that resolve to extracted RFP text or approved product-document chunks. Check required risk categories and JSON schema shape. Route failed checks to a correction/review branch rather than silently accepting the model response.

A reviewer should approve high-impact interpretations. The workflow should label the result as an AI-assisted first pass until that review is complete. See [n8n template pattern research](../n8n-template-pattern-research.md#6-add-a-deterministic-qa-gate-and-human-approval).
