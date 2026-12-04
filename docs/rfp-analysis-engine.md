# RFP Analysis Engine — Technical Deep Dive

> This chapter explains the RFP pipeline represented in the reviewed backend walkthrough. It distinguishes source-backed implementation details from validation work still required. The assistant supports analysis; it does not approve bids or make contractual commitments.

![Animated RFP analysis workflow](../assets/rfp-analysis-engine-flow.svg)

![RFP requirement-to-evidence traceability](../assets/rfp-evidence-traceability.svg)

The traceability view highlights the evidence chain reviewers should be able to follow: original requirement, normalized clause, retrieved source, verdict, and approval state.

## 1. The problem being solved

A security RFP can contain dozens or hundreds of requirements, often written as long compound statements. A reviewer must identify each requirement, find matching product evidence, decide whether the evidence fully addresses it, explain gaps, and prepare a response matrix.

The assistant is intended to reduce repetitive extraction and evidence discovery. The key output is not a confident-sounding paragraph; it is a traceable requirement-by-requirement assessment.

## 2. End-to-end pipeline

1. Upload a PDF, DOCX, XLSX, or plain-text document.
2. Extract text and table content.
3. Normalize candidate requirement lines and remove duplicates.
4. Decompose compound requirements where separate clauses need separate verdicts.
5. Process requirements in batches of 10, as described in the reviewed backend walkthrough.
6. Rewrite each requirement into a focused retrieval query.
7. Retrieve evidence using Pinecone dense search and BM25 lexical search.
8. Merge rankings using Reciprocal Rank Fusion (RRF).
9. Apply evidence-grounded assessment and assign a verdict.
10. Generate an Excel requirement matrix and Word narrative report.
11. Route the findings for qualified human review.

### Stage A — File intake and parsing

The reviewed parser supports PDF, DOCX, XLSX, and plain text. Candidate requirement extraction uses structural and lexical signals: bullets, requirement-related signal words, a length range of 12–500 characters, and deduplication.

This is a practical heuristic, not a complete RFP ontology. Numbered tables, merged cells, scanned PDFs, multi-column layouts, and compound clauses need dedicated test coverage.

**Important distinction:** extraction identifies candidate text. It does not prove that every extracted line is a genuine requirement or that every requirement has been found.

### Stage B — Requirement normalization

Normalize a candidate without changing its meaning:
- Preserve requirement IDs and section references.
- Remove repeated headers, page numbers, and obvious formatting noise.
- Retain modal language such as *must*, *shall*, *should*, and *may*.
- Preserve negation, thresholds, version numbers, protocols, and named standards.
- Split compound requirements into atomic sub-requirements only when each clause can be assessed independently.
- Keep a pointer from each normalized requirement to its original page, sheet, row, or paragraph where available.

Synthetic example:

**Original:** “The solution shall support role-based administration, multi-factor authentication, and audit export.”

Possible atomic requirements:
1. Role-based administration is supported.
2. Multi-factor authentication is supported.
3. Audit events can be exported.

Do not lose the original compound statement. Retain parent-child traceability so the reviewer can reconstruct the customer's wording.

### Stage C — Batch processing

The reviewed walkthrough describes analysis in batches of **10 requirements**. Batching helps control prompt size and makes progress reporting easier. It does not remove the need for per-requirement evidence.

Recommended batch contract:

| Field | Purpose |
|---|---|
| batch_id | Stable identifier for retry and audit |
| requirement_id | Stable ID for one extracted requirement |
| source_location | Page, sheet/row, or paragraph |
| original_text | Exact customer wording |
| normalized_text | Cleaned wording used for analysis |
| sub_requirement_ids | Child clauses when decomposed |
| status | Pending / processing / complete / failed |
| evidence_refs | Retrieved source identifiers |

A production-grade implementation should make batch processing idempotent: retrying a failed batch must not duplicate report rows or overwrite a completed result with an empty response.

### Stage D — Evidence retrieval

Each requirement is converted into a focused retrieval query. Compound requirements may be decomposed so one broad sentence does not retrieve evidence for only its easiest clause.

The backend retrieval path combines:
- Dense vector search in Pinecone.
- Sparse lexical retrieval using BM25 (rank-bm25).
- Reciprocal Rank Fusion to merge ranked results.
- A grounding guard before generation.

Dense search can match paraphrases; BM25 can surface exact acronyms, standards, product names, version strings, and technical identifiers.

Retrieved evidence should retain source title, URL or document identity, section, source type, and a short supporting excerpt. Internal-only sources must not be disclosed to audiences who are not authorized to see them.

### Stage E — Verdict and explanation

The analyzer uses four verdict labels:

| Verdict | Meaning | Required reviewer check |
|---|---|---|
| **Present** | Evidence directly supports the requirement's material scope | Confirm exact scope, edition, deployment mode, and conditions |
| **Partial** | Some parts are supported, but one or more material conditions differ or remain unmet | Identify supported and unsupported sub-clauses |
| **Absent** | Reviewed evidence indicates that the requirement is unsupported | Confirm the evidence corpus is complete and current |
| **Unclear** | Evidence is missing, ambiguous, conflicting, or insufficient | Request clarification or Product Manager validation |

An empty search result should not automatically become **Absent**. It may mean the right document was not indexed, the query was poorly formed, or the source uses different terminology. In those cases, **Unclear** is safer.

The code walkthrough describes multiple model-assisted steps, including query rewriting/decomposition, a structured verdict/judge, PM-style response wording, and gap explanation. If a model call fails, the intended behavior is to surface a rerun/error warning rather than invent an Absent verdict.

### Confidence is not proof

A confidence value can help prioritize review, but unless calibrated against a labeled validation set, it is not a statistically reliable probability. The report should expose evidence and reasoning so a reviewer can independently challenge the verdict.

## 3. Report generation

The reviewed backend walkthrough identifies an Excel requirement matrix, a Word narrative report, and findings JSON as an intermediate structured representation.

A useful matrix should include requirement ID, original wording, normalized wording, verdict, confidence indicator, supporting evidence, gap explanation, source references, reviewer notes, and approval status.

A useful narrative should summarize coverage without hiding exceptions. It should call out Partial, Absent, and Unclear requirements and distinguish product facts from suggested response wording.

## 4. Failure modes and controls

| Failure mode | Why it matters | Control / next test |
|---|---|---|
| Scanned or image-only PDF | Text extraction may return little or no content | OCR path and extraction-quality warning |
| Table row split or merged cells | Requirement meaning can be lost | Preserve table headers and row context |
| Compound requirement | One supported clause can mask another unsupported clause | Atomic decomposition + parent traceability |
| Exact acronym missed | Dense retrieval may rank a related but wrong chunk | BM25 + dense retrieval + RRF |
| No evidence found | Retrieval failure is not proof of product absence | Use Unclear unless authoritative negative evidence exists |
| Conflicting documents | Old and new versions may disagree | Freshness metadata, source priority, reviewer escalation |
| LLM timeout / malformed JSON | Invalid structured verdict can leak into report | Schema validation, bounded retry, explicit failed state |
| Duplicate batch retry | Duplicate or inconsistent report rows | Stable IDs and idempotent writes |
| Unsupported customer promise | Legal / commercial exposure | Human approval and source-linked wording |

## 5. Evaluation plan

Build a synthetic and approved validation set with expert-labeled expected results.

Recommended metrics:
- **Requirement extraction precision:** true requirements extracted / all candidates extracted.
- **Requirement extraction recall:** true requirements extracted / all true requirements in the source.
- **Verdict accuracy and macro-F1:** inspect Partial and Unclear classes carefully.
- **Evidence precision:** fraction of cited evidence that genuinely supports the requirement.
- **Evidence coverage:** fraction of requirements with at least one relevant evidence item.
- **Unsupported-claim rate:** fraction of generated statements not entailed by cited evidence.
- **Reviewer acceptance:** share of findings accepted without material correction.
- **Processing reliability:** failed, retried, duplicated, and completed requirements per batch.

Report metrics by file type and requirement complexity. A high overall score can hide poor performance on scanned PDFs or compound requirements.

## 6. Human review workflow

A Product Manager or qualified Presales reviewer should validate:
1. The extracted requirement matches the customer's intent.
2. The cited document is authoritative and current.
3. The verdict reflects all material sub-clauses.
4. Any caveat is visible in the response wording.
5. The answer does not promise roadmap, unsupported deployment, or contractual capabilities.
6. The final customer response is approved through the organization's normal process.

## 7. Implementation evidence and status boundary

| Capability | What the reviewed source supports |
|---|---|
| PDF / DOCX / XLSX / text parser | Present in backend snapshot |
| Candidate extraction heuristics | Described in parser walkthrough |
| Requirement analysis in batches of 10 | Described in backend walkthrough |
| Present / Partial / Absent / Unclear labels | Present in analyzer design |
| Retrieval-assisted analysis | Present in backend architecture |
| Excel and Word report generation | Identified in report module walkthrough |
| OCR for scanned PDFs | Not established; validate or implement |
| Calibrated confidence scores | Not established |
| Expert-labeled benchmark and measured accuracy | Not established |
| End-to-end browser-to-RFP production workflow | Requires validation |

## 8. Security and data handling

RFPs may contain confidential customer architecture, security controls, personal data, or commercial terms. Keep raw RFPs, extracted text, generated reports, and logs out of the public repository. Apply access control, retention limits, encryption, upload-size limits, file-type validation, and redaction where appropriate.

**Bottom line:** the strongest claim is that the project contains a retrieval-assisted RFP analysis design and backend implementation path with structured verdicts and report generation. It is not an autonomous bid-approval system.
