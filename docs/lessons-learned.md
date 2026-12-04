# Engineering Lessons Learned

These notes are grounded in the implementation and change notes present in the uploaded project snapshot.

## 1. Semantic similarity is not enough for technical documentation

**Problem:** dense vector retrieval can miss exact acronyms, field names, identifiers, and status codes even when the source chunk contains them.

**Response:** add a BM25 keyword retrieval path and fuse dense and keyword rankings with Reciprocal Rank Fusion.

**Trade-off:** keyword matching improves exact-term recall but can introduce lexical matches that are less semantically relevant. Retrieval quality still needs evaluation against representative queries.

## 2. Keep source metadata through ingestion

Document ingestion needs useful metadata such as source filename, section, product/category, and source type. This helps filtering, traceability, and debugging.

The project includes Markdown loading and chunking services, plus ingestion scripts. The public portfolio should use synthetic documentation examples rather than republishing internal source material.

## 3. Make degraded behavior visible

The code includes offline/degraded paths when provider credentials or services are unavailable.

**Lesson:** an offline fallback is valuable for development continuity, but it must not be mistaken for a successful live model response. The RFP analyzer includes checks intended to distinguish intentional offline mode from provider failures after retries.

## 4. Rate limits need pacing as well as retries

The LLM service includes per-provider rate limiters and retry handling for transient failures. This addresses bursty workloads, especially when an RFP requirement triggers several model calls.

**Lesson:** retries alone may not prevent repeated rate-limit errors when requests arrive too quickly. Pacing and bounded retry behavior should be considered together.

## 5. Treat RFP verdicts as evidence-based decision support

The RFP analyzer retrieves documentation for each requirement and produces structured verdicts with supporting evidence. The implementation also contains deterministic rules and fallback behavior.

**Lesson:** a verdict without relevant evidence is not enough. Unclear or unsupported requirements should remain visibly uncertain, and a human should verify findings before bid submission.

## 6. Separate workflow orchestration from application logic

The current snapshot uses n8n for triggers and integrations, while FastAPI hosts the core application services.

**Lesson:** this division makes the backend easier to test independently and keeps workflow definitions focused on orchestration.

## 7. Workflow exports need an implementation-status review

The five exported n8n workflows include working node definitions for their core paths, but some downstream notification areas are represented only by sticky notes.

**Lesson:** distinguish executable nodes from design notes and placeholders when documenting progress.

## 8. Tests are useful evidence, but not proof of production readiness

The uploaded archive's test suite ran locally with 16 passing tests. The run also emitted deprecation warnings.

This validates the covered test cases in that local environment only. It does not establish production deployment, security, scalability, provider availability, or end-to-end behavior with live third-party credentials.

## Follow-up engineering work

- Add a repeatable retrieval evaluation set with expected source documents.
- Measure recall and answer faithfulness before tuning retrieval thresholds.
- Replace deprecated framework lifecycle hooks.
- Add integration tests for external providers and workflow hand-offs using mocks or test accounts.
- Review CORS, authentication, upload limits, and secrets management before deployment.
- Add sanitized demo data and end-to-end walkthroughs.
