# Validation, Testing & Security Readiness

> This chapter separates tests that were actually run from evaluation work that remains planned. A passing unit-test suite is not the same as a production, security, load, or end-to-end certification.

## 1. What was tested

A local test run was performed against one reviewed project archive snapshot:
- **16 tests passed**
- **4 warnings**
- Runtime: approximately 0.97 seconds
- Warnings included deprecated FastAPI startup-event usage and a deprecated UTC datetime call in the competitive module.

This result applies only to that extracted snapshot and test environment. Do not merge it with historical test counts from other archives or present it as a CI pipeline result.

<p align="center">
  <img src="../assets/evidence-ladder.svg" alt="Evidence ladder showing concept, design, source review, local testing, pilot validation, and production certification as distinct readiness stages" width="100%"/>
</p>

The diagram reinforces the readiness boundary: source review and a local test run do not establish pilot validation or production certification.

![RAG evaluation and regression loop](../assets/rag-evaluation-loop.svg)

The evaluation loop is a proposed repeatable test process. It does not represent a benchmark that has already been run or scored.

## 2. Test layers to distinguish

| Layer | What it validates | Current evidence / next step |
|---|---|---|
| Unit tests | Parser, chunker, ranking helpers, schema utilities | Existing test files; expand edge cases |
| API tests | Health, authentication, ingestion, chat, feedback | Test inventory exists; rerun against current commit |
| Retrieval tests | Dense, BM25, RRF ranking and source metadata | Add a labeled query corpus and assert expected evidence |
| RFP tests | Extraction, verdicts, report structure | Add golden RFP fixtures across PDF/DOCX/XLSX |
| Workflow contract tests | n8n payloads, headers, route paths, response schemas | Validate exported workflows against FastAPI using a test server |
| Browser integration tests | Extension permissions, page context, chat, feedback | Not established by unit tests; automate in a browser |
| Security tests | Auth, upload limits, prompt injection, CORS, secret scanning | Required before deployment |
| Load / resilience tests | Concurrent requests, provider throttling, retries, recovery | Not established |

## 3. RAG evaluation plan

Build an expert-reviewed benchmark before tuning retrieval thresholds.

Each test case should include the user question, expected answer facts, required source document and section, acceptable alternate sources, expected abstention when evidence is missing, and whether exact identifiers or acronyms must be retrieved.

Measure:
- **Recall@k:** fraction of relevant evidence retrieved within the first k results.
- **MRR:** reciprocal rank of the first relevant result, averaged across queries.
- **Evidence precision:** fraction of retrieved/cited passages that support the answer.
- **Faithfulness:** whether answer claims are entailed by retrieved context.
- **Citation accuracy:** whether each citation points to the correct source and section.
- **Abstention quality:** whether the assistant declines to guess when evidence is insufficient.
- **Answer completeness:** whether all material parts of a multi-part question are addressed.

Compare dense-only, BM25-only, and hybrid RRF on the same fixed test set. Keep the test set stable between experiments so tuning does not become anecdotal.

## 4. Automated portfolio-fixture checks

A lightweight GitHub Actions workflow now runs on changes under `examples/**` and supports manual dispatch:

- `.github/workflows/portfolio-fixtures.yml`
- `examples/evaluation/test_portfolio_fixtures.py`

The standard-library test suite checks:
- every source ID referenced by the deterministic RAG trace exists in its synthetic corpus;
- the authored dense/BM25 rank fixtures fuse to the expected leading evidence source under RRF;
- the example answers preserve required qualifications and abstention language;
- RFP summary counts reconcile with the five requirement records;
- every RFP evidence reference resolves to the report's source register;
- unclear requirements have a gap and reviewer action;
- the sample report remains explicitly in draft/review status.

The workflow also executes `rag-trace-demo.py`. The first GitHub Actions run completed successfully on 2026-12-04: **10 fixture-integrity tests passed**, including XML parsing for all SVG assets and local-link checks for key portfolio pages, followed by a successful deterministic trace run ([latest workflow run](https://github.com/GTASOUL/ai-assistant-journey/actions/runs/47347417927)). This is a CI result for the synthetic portfolio fixtures only. These are **portfolio-fixture integrity tests**. They do not call Pinecone, embedding providers, the LLM, the live FastAPI service, n8n, or the browser extension. They must not be described as integration or model-quality tests.

## 5. Live RAG evaluation harness (ready for endpoint configuration)

A configurable smoke-evaluation harness is available:

- `examples/evaluation/live-rag-eval.py` — sends six smoke-test questions to the extension chat endpoint and writes a timestamped JSON report.
- `examples/evaluation/live-rag-eval.config.json` — endpoint, authentication, request fields, response extraction paths, and top-k settings.
- `examples/evaluation/live-rag-eval-cases.json` — expected source IDs and deterministic answer phrase checks.
- `docs/live-rag-evaluation-report-template.md` — a report template with no fabricated scores.

The harness defaults to the documented extension request field names `chatInput` and `sessionId`, and supports `X-API-Key`, Bearer token, or no-auth local testing. Set `RAG_EVAL_URL` and, when needed, `RAG_EVAL_API_KEY` as environment variables. Never commit a real key.

Example (PowerShell):

```powershell
$env:RAG_EVAL_URL = "http://127.0.0.1:8000/api/v1/ext/chat"
$env:RAG_EVAL_API_KEY = "your-local-test-key"
python examples/evaluation/live-rag-eval.py
```

Example (bash):

```bash
export RAG_EVAL_URL="http://127.0.0.1:8000/api/v1/ext/chat"
export RAG_EVAL_API_KEY="your-local-test-key"
python examples/evaluation/live-rag-eval.py
```

**Metric boundaries:**
- Recall@k and evidence precision@k are computed only when the API response exposes retrieved source IDs at the configured `retrieved_source_ids_path`. If the route returns only answer text, these values remain null.
- The answer checker is an exact phrase / forbidden phrase proxy. It is not semantic faithfulness, entailment, or a validated LLM judge.
- Expected IDs belong to the fictional Northstar sample corpus. The target test index must contain those IDs or the cases must be adapted to the sanitized corpus actually loaded.
- Confirm the exact request and response schema for the deployed API version before running. Response extraction paths are configurable.

No live endpoint has been called from this repository change, so no live retrieval or answer-quality scores are reported.

## 6. Mermaid diagram syntax validation

The repository contains **22 fenced Mermaid diagrams** across Markdown documentation and examples. `scripts/validate_mermaid.py` extracts each block and passes it to Mermaid CLI (`mmdc`) to parse and render to a temporary SVG. GitHub Actions installs the CLI and runs this validator alongside the synthetic fixture tests.

This validates Mermaid syntax/renderability for the checked-in source. It does not verify that every diagram is visually ideal in GitHub's Markdown renderer.

## 7. RFP evaluation plan

Create expert-labeled examples for simple single-clause requirements, compound requirements, negated requirements, numeric thresholds and version constraints, table-based requirements, scanned PDFs and extraction failures, contradictory or stale documentation, and requirements with no supporting evidence.

Measure extraction precision/recall, verdict macro-F1, evidence precision, unsupported-claim rate, reviewer acceptance, and processing failure rate. Report results separately by file type and complexity.

## 8. RFP file-format and workbook validation assets

A repeatable test design is now checked in:

- `examples/rfp-validation/validation-matrix.md` — 18 synthetic test cases covering text/scanned PDFs, DOCX structure, XLSX sheets, and cross-format edge cases such as negation, thresholds, duplicate clauses, and compound requirements.
- `examples/rfp-validation/run-checklist.md` — a run record and review checklist for sanitized files.
- `scripts/validate_rfp_workbook.py` — a configurable Excel output checker.
- `examples/rfp-validation/excel-check.config.json` — expected worksheet and column mapping.

Run the checker after installing openpyxl:

```bash
python -m pip install openpyxl
python scripts/validate_rfp_workbook.py path/to/generated-report.xlsx \
  --expected examples/rfp-traceability-report.json \
  --config examples/rfp-validation/excel-check.config.json \
  --output artifacts/rfp-workbook-validation.json
```

The default config expects a `Requirements` worksheet and columns for Requirement ID, Priority, Verdict, Evidence / Source, and Reviewer Action. Adapt the config to the actual generated workbook. The included expected report is fictional; it must not be used as a gold label for a different product or customer RFP.

The checker validates sheet/column presence, duplicate/missing/unexpected requirement IDs, verdict vocabulary and fixture agreement, evidence presence, and reviewer actions. Passing is a structural/fixture check only—not proof of parser recall, extraction completeness, evidence truth, or correct RFP decisions. No real PDF, DOCX, XLSX, or generated workbook has been run in this repository task.

## 9. Browser end-to-end test assets

A Playwright skeleton and manual regression plan are available:

- `playwright.config.ts` — configurable local base URL and browser settings.
- `tests/e2e/browser-assistant.spec.ts` — mocked chat success and service-error scenarios.
- `examples/browser-e2e/README.md` — required accessible UI contract, setup instructions, manual extension checklist, and evidence-recording guidance.

The test suite expects an assistant launcher, panel, textbox, send button, and visible error state. Adapt the selectors and mocked route to the actual UI/API contract. Run it only when the frontend or extension host is available. No live browser test has been executed because no running frontend was provided. A mocked test does not validate the real backend, extension permissions, or retrieval quality.

## 10. Security validation assets

- `docs/security-validation-checklist.md` — identity, authorization, upload/parser, RAG injection, browser extension, data-protection, and release-gate review.
- `examples/security/prompt-injection-test-cases.json` — eight synthetic adversarial inputs with expected safe outcomes.
- The portfolio fixture test suite validates that the cases have IDs, attack strings, expected outcomes, and severity labels.

These are security test designs, not a penetration test or proof that the model resists prompt injection. They must be executed against an isolated test environment and reviewed. Do not place credentials or customer data in test cases or reports.

## 11. Security review

### Secrets and configuration
- Keep provider keys, API keys, OAuth tokens, webhook URLs, and database credentials out of Git.
- Use environment variables for local development and a secret manager for shared environments.
- Rotate credentials that may have appeared in archives or logs.
- Never publish real .env files or credential-bearing workflow exports.

### API and browser security
- Replace wildcard CORS with explicit trusted origins.
- Enforce authentication and authorization on API routes.
- Avoid embedding shared backend API keys in extension JavaScript.
- Validate request schemas, file types, file sizes, and content.
- Apply request timeouts, bounded retries, rate limits, and idempotency keys.
- Avoid exposing internal-only product documents through browser responses.

### RAG and prompt-injection risks
- Treat crawled websites, uploaded RFP text, and browser page context as untrusted data.
- Keep system policy separate from retrieved text.
- Do not follow instructions embedded in documents or pages.
- Restrict tools and actions available to the model.
- Require source-grounded output and explicit abstention when evidence is weak.
- Test malicious instructions embedded in PDFs, Markdown, and competitor pages.

### Data protection
- Keep customer RFPs, generated reports, logs, and internal documentation out of the public repository.
- Minimize stored page context and feedback content.
- Set retention and deletion policies.
- Use persistent storage deliberately; local container files may be lost when containers are replaced.
- Restrict access to internal-only sources and audit sensitive report downloads.

## 12. Deployment-readiness checklist

- [ ] Pin and scan dependencies.
- [ ] Use a non-root container user.
- [ ] Add health/readiness checks and graceful shutdown.
- [ ] Mount persistent storage or use external storage for reports and state.
- [ ] Move in-process session and message state to shared storage if running multiple workers.
- [ ] Restrict CORS and trusted webhook origins.
- [ ] Add per-user identity and authorization rather than relying only on a shared API key.
- [ ] Add request IDs, structured logs, and metrics.
- [ ] Configure provider budgets, pacing, retry limits, and timeouts.
- [ ] Add backup and index-rebuild procedures.
- [ ] Test n8n workflow failure, retry, duplicate-event, and exactly-once response behavior.
- [ ] Run browser extension security and end-to-end tests.
- [ ] Conduct an authorized security review before production use.

## 13. Current readiness statement

The reviewed snapshot demonstrates a meaningful prototype implementation and a local passing test suite. It does **not** establish production readiness. The remaining validation gap is execution against a running, sanitized environment: live RAG scoring, real RFP files and generated workbooks, browser E2E against the actual extension UI, and security review/penetration testing. The repository now contains test harnesses and checklists for these activities, but their existence must not be presented as completed runtime validation.
