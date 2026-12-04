# Architecture Notes

## High-level design

<p align="center">
  <img src="../assets/system-overview.svg" alt="System overview connecting knowledge sources, n8n orchestration, FastAPI services, hybrid retrieval, RFP analysis, and browser assistant" width="100%"/>
</p>

The current project snapshot separates workflow orchestration, API/application logic, retrieval infrastructure, and the browser interface.

```mermaid
flowchart LR
    U[User] --> E[Browser Extension]
    E --> N[n8n Chat Webhook]
    N --> A[FastAPI API]
    A --> R[RAG Orchestrator]
    R --> V[Vector Store]
    R --> K[BM25 Keyword Index]
    R --> L[LLM / Embedding Providers]
    A --> P[RFP Parser and Analyzer]
    I[Cloud Document Folder] --> W[n8n Ingestion Workflow]
    W --> A
    A --> V
```

This is a conceptual view of the code and workflow exports, not a live deployment diagram.

## Retrieval pipeline

The retrieval implementation combines two complementary search paths:

1. **Dense retrieval:** query embeddings are used to search the vector store.
2. **Keyword retrieval:** a BM25 index ranks chunks by lexical overlap.
3. **Fusion:** Reciprocal Rank Fusion (RRF) combines the ranked result lists.
4. **Keyword rescue:** configuration can allow keyword matches to remain eligible even when their dense similarity score is below the normal threshold.
5. **Grounded generation:** retrieved context is passed to the answer-generation layer.

### Why hybrid retrieval was introduced

The project change notes describe a failure mode in dense-only retrieval: exact technical tokens and acronyms could be present in a document chunk but still fall below the semantic similarity threshold. This could lead to an incorrect "not documented" response.

The change notes report offline diagnostic examples where hybrid retrieval surfaced matches that dense-only retrieval had missed. Those examples are project-reported diagnostics, not a general benchmark.

### Index persistence and development fallback

- Pinecone is the configured persistent vector-store integration.
- An in-memory vector-store fallback supports local development when the external store is unavailable.
- The BM25 index is maintained in-process and can be hydrated from stored vectors during application startup.

The in-memory fallback is not persistent across restarts.

## Technology stack at a glance

<p align="center">
  <img src="../assets/tech-stack.svg" alt="Technology stack grouped by sources, orchestration, services, retrieval, and generation providers" width="100%"/>
</p>

The graphic summarizes tools explored or represented across project snapshots; it should not be read as proof that every provider is active in one deployment.

## Embeddings and language-model providers

The code includes a primary embedding/model provider integration and fallback provider paths. If provider credentials are absent, deterministic offline embeddings and extractive/degraded responses allow parts of the pipeline to run locally.

Offline mode is useful for development and tests, but it should not be presented as equivalent to live model-backed answer quality.

## RFP analysis pipeline

The RFP path is represented as:

1. Extract text from supported file formats (PDF, DOCX, XLSX, and plain text).
2. Identify and deduplicate candidate requirement lines.
3. Retrieve relevant product-documentation chunks for each requirement.
4. Assess the requirement against retrieved evidence.
5. Produce structured findings and report outputs.

The analyzer's documented verdict vocabulary includes Present, Partial, Absent, and Unclear. Findings should be checked against cited source material by a human before being used in a bid or customer commitment.

## n8n responsibilities

The exported workflows handle:
- Chat webhook validation and API forwarding.
- Scheduled/manual Markdown ingestion.
- Feedback intake and routing.
- Scheduled document freshness checks.
- Weekly competitive-intelligence digest triggering.

The workflow exports are configuration artifacts. Their presence does not prove that credentials, external services, schedules, or production deployments are currently configured.

## Security and deployment considerations

Before any public release or deployment:
- Keep API keys and secrets outside source control.
- Restrict CORS to approved origins.
- Use authentication and authorization appropriate to the deployment.
- Avoid exposing internal endpoints, customer documents, or proprietary knowledge-base content.
- Review file-upload validation, size limits, logging, and retention.
- Treat generated RFP assessments as decision support requiring human review.
