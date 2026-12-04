# Workflow Blueprints: n8n, FastAPI & Hybrid RAG

> Implementation-oriented workflow maps using actual node names, API routes, retrieval methods, and service terminology from the reviewed project material. These are architecture diagrams, not live execution traces.

## 1. Hybrid RAG: ingestion and answering

![Hybrid RAG workflow](../assets/hybrid-rag-workflow.svg)

### Offline ingestion

| Stage | Actual component | Responsibility |
|---|---|---|
| Website source | Documentation crawler | Fetch product pages and retain canonical source URLs |
| Supplementary source | Microsoft OneDrive folder: testing_docs | Locate and download Markdown references |
| File shaping | n8n Code node | Decode binary base64 to UTF-8; build metadata |
| API handoff | HTTP Request → POST /api/v1/ingest | Send content and metadata to FastAPI |
| Parsing | Markdown / HTML loaders | Normalize content and preserve headings and provenance |
| Chunking | Structure-aware chunker | Recorded settings: 800-character chunks, 120-character overlap |
| Embeddings | Mistral mistral-embed | 1024-dimensional vectors in reviewed backend snapshot |
| Dense index | Pinecone upsert | Store vectors and metadata |
| Sparse index | rank-bm25 / BM25 | Lexical index for exact technical terms, IDs, and acronyms |

The reviewed backend uses Mistral mistral-embed at 1024 dimensions. Earlier n8n experimentation used a different embedding setup; do not present these as one shared live configuration.

### Online question answering

1. Receive a user question through chat or the browser-extension adapter.
2. Detect intent; greetings can bypass the full retrieval path.
3. Rewrite or condense follow-up questions while preserving intent.
4. Run dense retrieval against Pinecone and sparse retrieval using BM25.
5. Merge rankings using Reciprocal Rank Fusion (RRF), rather than adding incomparable raw scores.
6. Select context and apply grounding checks.
7. Generate an answer through the LLM service, with request pacing, retries, and provider fallback.
8. Return source references derived from retrieved metadata.

The RAG notes record top-k = 6 and a 0.35 threshold for a particular configuration. These are snapshot-specific values, not universal defaults.

## 2. Five n8n workflow blueprints

![Five n8n and FastAPI workflows](../assets/n8n-fastapi-workflow-blueprints.svg)

### Workflow 01 — OneDrive Markdown ingestion

**Triggers:** Schedule Trigger (every 6 hours) and Manual Trigger.

**Node path:** Microsoft OneDrive search folder → get folder children → filter .md → download file → Code node (base64 to UTF-8, metadata shaping) → HTTP Request → POST /api/v1/ingest.

The request uses an X-API-Key header supplied through environment configuration. FastAPI handles parsing, chunking, embedding, and index upsert.

### Workflow 02 — Chat request

**Trigger:** Webhook Trigger.

**Node path:** Webhook → validate message/session fields → HTTP Request → POST /api/v1/chat → FastAPI RAG service → Respond to Webhook.

The RAG service performs intent detection, query rewrite, Pinecone dense retrieval, BM25 retrieval, RRF, grounding, and LLM generation. The extension adapter separately exposes /api/v1/ext/chat; keep the two route contexts distinct.

### Workflow 03 — Feedback (Gmail + Google Sheets + FastAPI)

**Trigger:** Webhook Trigger receiving feedback.

**Node path:** Webhook → Code node normalizes message_id, session_id, rating and comment → HTTP Request to POST /api/v1/feedback → IF rating = down → Gmail alert; Google Sheets logging → webhook response.

**Review items:** credentials need configuration. The exported branches and response wiring need runtime testing to ensure the webhook responds exactly once. The workflow's allowedOrigins wildcard should be restricted before deployment. Feedback collection is evidenced; automatic answer learning or re-ranking from votes is not established.

### Workflow 04 — Weekly documentation freshness

**Triggers:** Schedule Trigger (Monday 03:00) and Manual Trigger.

**Node path:** HTTP Request to POST /api/v1/crawl → FastAPI crawler → IF new + changed + removed count > 0 → Code node formats crawl diff.

The summary includes pages crawled, new/changed/removed/unchanged counts, URLs, and chunks re-ingested. The Slack/Email delivery shown in the export is a sticky-note placeholder, not a configured notification node.

Crawler design notes include robots.txt handling, crawl delay, content hashes, stable IDs, and incremental updates. Confirm runtime behaviour with tests and logs.

### Workflow 05 — Weekly competitive intelligence

**Triggers:** Schedule Trigger (Monday 07:00) and Manual Trigger.

**Node path:** HTTP Request to POST /api/v1/weekly-digest → FastAPI fetches competitor pages and extracts facts → Code node formats fetch status, new facts, and implications.

Teams / Email / Dataverse delivery is a sticky-note placeholder in the reviewed export, not an executable delivery integration. One separately reviewed archive had a minimal competitive.py reconstruction because the original file was empty; preserve that provenance caveat.

## 3. RFP analysis workflow

The reviewed backend snapshot includes an RFP parser and analyzer. The flow is decision support, not automated contractual approval.

1. Upload PDF, DOCX, XLSX, or plain text.
2. Extract candidate requirement lines using bullets, signal terms, length bounds, and deduplication.
3. Decompose compound requirements into focused retrieval queries where needed.
4. Retrieve evidence using dense + BM25 hybrid retrieval and RRF.
5. Assess each requirement as **Present**, **Partial**, **Absent**, or **Unclear**.
6. Return evidence, explanation, and a confidence value (a model signal, not calibrated probability).
7. Review requirements in batches of 10 in the described workflow.
8. Generate Excel requirement matrices and Word narrative reports in the reviewed backend walkthrough.

A false Present verdict can create customer or contractual risk. Keep human review in the loop.

## 4. Browser assistant and battlecard path

The reviewed backend walkthrough identifies extension routes including /api/v1/ext/chat, /api/v1/ext/feedback, /api/v1/ext/rfp, and /api/v1/ext/rfp-report. The competitive API surface includes /api/v1/battlecard and /api/v1/page-context.

The intended battlecard compares claims extracted from the current competitor page against retrieved product evidence. Preserve source provenance for every material claim. “Not found in reviewed sources” must not be turned into “does not exist.”

Extension source folders were present in the reviewed ZIP archive, but the complete browser-to-backend battlecard path still needs end-to-end validation.

## 5. API route reference

| Route | Purpose |
|---|---|
| /api/v1/ingest | Ingest website or supplementary content |
| /api/v1/search | Search indexed knowledge |
| /api/v1/chat | Chat / RAG response |
| /api/v1/feedback | Persist feedback |
| /api/v1/metrics | Metrics endpoint |
| /api/v1/crawl | Documentation crawl / freshness |
| /api/v1/rfp/upload | Upload and parse RFP |
| /api/v1/rfp/analyze | Analyze extracted requirements |
| /api/v1/rfp/report | Generate RFP report |
| /api/v1/battlecard | Generate competitor battlecard |
| /api/v1/weekly-digest | Generate competitive digest |
| /api/v1/page-context | Process page context |
| /api/v1/ext/chat | Browser-extension chat adapter |

These route names are from the reviewed backend walkthrough, not public service URLs.

## 6. Implementation status and validation boundary

| Capability | Evidence-based status |
|---|---|
| FastAPI chat, ingestion, feedback, crawl, RFP and competitive route families | Present in reviewed backend snapshot |
| Dense retrieval + BM25 + RRF | Implemented in reviewed backend snapshot |
| Mistral mistral-embed, 1024 dimensions | Identified in reviewed backend snapshot |
| Five n8n workflow exports | Present in reviewed workflow archive |
| OneDrive Markdown ingestion | Represented in n8n export |
| Gmail negative-feedback alert and Google Sheets logging | Nodes represented; credentials/runtime need validation |
| Freshness notifications | Placeholder only |
| Competitive digest delivery | Placeholder only |
| Extension and battlecard route family | Source/API surface present; end-to-end validation outstanding |
| Cross-encoder reranking | Planned |
| Formal RAG golden-set evaluation | Planned / gap |

## 7. Security and operational checklist

- Keep X-API-Key and provider credentials in environment variables or a secret manager, never in Git.
- Restrict CORS and webhook origins to approved clients.
- Validate file types, payload sizes, and request schemas.
- Treat crawled page text as untrusted data; defend against indirect prompt injection.
- Add timeouts, bounded retries, idempotency, and duplicate-event handling.
- Verify webhook response logic executes exactly once.
- Persist reports and feedback outside ephemeral containers where required.
- Add observability for workflow failures, API latency, provider rate limits, and crawl changes.
- Test n8n-to-FastAPI contracts and browser-extension calls end to end.

---

*Diagrams describe architecture and workflow intent; they are not live execution traces. Validate credentials, schedules, external integrations, and runtime behaviour before describing a capability as operational.*
