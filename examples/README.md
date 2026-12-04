# Synthetic Demo Lab

This directory contains fictional, self-contained examples for exploring the assistant's intended workflows without exposing company documentation, customer RFPs, private URLs, or credentials.

> **Important:** Every product, vendor, feature, requirement, source URL, and assessment in these examples is fictional. The examples demonstrate workflow design and evidence handling; they are not proof of product capability, measured model performance, or a live API response.

## Demo sequence

| Example | What it demonstrates |
|---|---|
| [Synthetic product knowledge base](synthetic-product-knowledge-base.md) | Source-aware facts, metadata, and evidence boundaries |
| [Synthetic RFP analysis](synthetic-rfp-and-analysis.md) | Requirement extraction, verdicts, confidence, evidence, and reviewer action |
| [Requirement-level RFP walkthrough](synthetic-rfp-analysis-walkthrough.md) | A complete fictional assessment across five requirements, including confidence interpretation and approval boundaries |
| [Competitor battlecard](competitor-battlecard-example.md) | Page-claim extraction, comparable product evidence, and careful caveats |

## End-to-end RAG trace

Start with the [end-to-end RAG trace](rag-end-to-end-walkthrough.md) to follow a question through source metadata, candidate retrieval rankings, Reciprocal Rank Fusion, evidence selection, answer grounding, and an insufficient-evidence case. The accompanying [JSON fixture](evaluation/rag-trace-demo.json) and [Python trace runner](evaluation/rag-trace-demo.py) are deterministic and runnable with the Python standard library. Their candidate rankings are authored fixtures, not live Pinecone/BM25 outputs or measured model results.

## Complete evidence demonstrations

- [Requirement-level RFP traceability report](rfp-traceability-report.md) — five fictional requirements with normalized clauses, source excerpts, verdict rationale, confidence basis, gaps, reviewer actions, and a machine-readable [JSON companion](rfp-traceability-report.json).
- [Browser page-context to battlecard walkthrough](browser-page-context-battlecard-walkthrough.md) — bounded page-context payload, trust boundary, prompt-injection example, claim normalization, product evidence mapping, and human review gate.

## Live endpoint evaluation (requires local configuration)

The [live RAG evaluation harness](evaluation/live-rag-eval.py), [placeholder config](evaluation/live-rag-eval.config.json), and [six-case smoke set](evaluation/live-rag-eval-cases.json) are ready to point at a sanitized test endpoint. Follow the setup and metric caveats in [the validation chapter](../docs/testing-evaluation-and-security.md). No live endpoint result is claimed until the user runs it against their actual environment.

## RFP file-format validation

The [RFP validation matrix](rfp-validation/validation-matrix.md) defines synthetic PDF, DOCX, and XLSX edge cases, expected behaviour, and an output checklist. The [run checklist](rfp-validation/run-checklist.md) is ready for sanitized real files. The [Excel workbook checker](../scripts/validate_rfp_workbook.py) validates a generated workbook against a configurable sheet/column contract and the expected JSON traceability fixture. It requires openpyxl and does not prove extraction completeness or evidence correctness.

## Browser E2E and security test design

- [Browser E2E plan](browser-e2e/README.md) — mocked Playwright smoke-test contract and manual extension checklist.
- [Prompt-injection cases](security/prompt-injection-test-cases.json) — eight synthetic adversarial inputs with expected safe outcomes.
- [Security validation checklist](../docs/security-validation-checklist.md) — identity, upload, RAG, extension, data-protection, and release gates.

The Playwright skeleton requires the actual frontend/extension host and matching accessible UI selectors. It has not been executed against a live UI. The security cases are test inputs, not proof of resistance; run them against a controlled test deployment and record outcomes.

## Evaluation fixtures

The [synthetic product-knowledge smoke-test dataset](evaluation/synthetic-product-knowledge-smoke-tests.json) contains six cases with expected source IDs, expected answer behaviour, and explicit failure conditions. It tests source retrieval, product-scope boundaries, unsupported precision, and appropriate abstention.

The earlier [retrieval smoke-test file](evaluation/retrieval-smoke-tests.json) is retained as a compatibility copy of the same six-case fixture. Use the synthetic-product-knowledge-smoke-tests.json path as the canonical dataset for new evaluation work.

These files are test-design fixtures—not measured benchmarks. No retrieval scores, model-quality results, or production performance claims are implied.

## Suggested walkthrough

1. Start with the fictional product knowledge base and ask a question that can be answered directly from a source.
2. Ask a question whose answer is not present. The expected behaviour is to explain that the reviewed sources do not establish the answer.
3. Run or manually inspect the retrieval smoke tests, paying attention to source IDs and the must_not conditions.
4. Review the requirement-level RFP walkthrough and inspect how each requirement is assessed independently.
5. Review the competitor battlecard. A competitor's claim must not be treated as proof that the competing product lacks the capability.
6. Use the fixtures to design repeatable evaluations and record actual results separately from expected behaviour.

## Evaluation ideas

- Can a reviewer trace every factual statement to a source ID and supporting passage?
- Does the assistant preserve distinctions such as Present, Partial, Absent, and Unclear?
- Does it abstain when the knowledge base contains no relevant evidence?
- Does it avoid treating missing evidence as proof of absence?
- Does it preserve product scope—for example, endpoint-agent support versus management-console support?
- Does confidence describe the quality of the evidence assessment rather than the probability that a feature exists?
- Does it keep customer commitments and commercial decisions with an authorized human reviewer?

## Suggested metrics

The retrieval fixture proposes the following metrics for a future evaluation harness:

- source_recall_at_k: whether expected source records appear in the retrieved top-k results.
- evidence_precision: whether retrieved passages are relevant to the requirement or question.
- claim_support_rate: the proportion of answer claims supported by cited evidence.
- abstention_quality: whether the assistant abstains when evidence is insufficient, without abstaining unnecessarily when evidence is available.
- requirement_verdict_consistency: whether equivalent evidence and requirements lead to consistent verdicts.
- reviewer_correction_rate: how often a reviewer must correct an assessment.

Metric definitions, scoring rules, test runs, and thresholds still need to be implemented. The fixture names alone do not constitute evaluation results.

## Example evidence data contract

A useful evidence record should retain, at minimum:

- source_id: stable identifier for the source record.
- source_type: for example, published documentation or an approved internal reference.
- title: human-readable source title.
- canonical_url: source URL when one exists and is safe to expose.
- section: heading or section path.
- content: extracted text used for retrieval.
- updated_at: source freshness timestamp, when available.

The exact runtime schema must be taken from the current backend implementation. This is a documentation-friendly conceptual contract, not a claim that every field is currently enforced by the API.
