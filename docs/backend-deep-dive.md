# Backend Deep Dive

> This page records the backend walkthrough from a separate sanitized RAR snapshot containing 52 files. It is a code-reading summary, not a claim that the service is deployed or production-ready. Some modules were reviewed at docstring/structure level rather than line by line. Treat runtime behavior and configuration values as specific to this snapshot.

## 1. Backend at a glance

The backend supports three main flows:

1. **Chat:** the browser extension calls `/api/v1/ext/chat`. Greetings can receive a direct response. Other questions go through query rewriting, hybrid retrieval (Pinecone dense search + BM25 keyword search), Reciprocal Rank Fusion (RRF), and grounded LLM generation.
2. **RFP analysis:** a file is uploaded, candidate requirements are extracted, requirements are analyzed in batches of 10, and each receives a verdict: Present, Partial, Absent, or Unclear. Findings can be exported to Excel and Word reports.
3. **Knowledge freshness:** documentation pages are crawled, changed pages are detected, and changed content can be re-embedded. Email notifications are part of the described design, subject to SMTP configuration.

This is a conceptual summary of the reviewed source. It does not prove that every external integration is configured or currently running.

## 2. Root-level files

| File | Responsibility | Notes |
|---|---|---|
| `Dockerfile` | Builds a Python 3.12 slim image, installs requirements, copies `app/`, and starts Uvicorn on port 8000. | The reviewed Dockerfile does not copy `scripts/`, `knowledge_base/`, or `data/` into the image. |
| `.env.example` | Template for runtime configuration. | The walkthrough noted that `MISTRAL_API_KEY_2` was absent even though the code supports it. |
| `requirements.txt` | Dependency ranges. | Described as having looser version constraints. |
| `requirements-locked.txt` | Exact dependency pins. | The walkthrough described it as targeting Python 3.10–3.12. |
| `diag.py` | Compares dense-only and hybrid retrieval diagnostics. | Helps inspect keyword results that dense search may have missed. |

## 3. Application structure

### 3.1 Application entry point and configuration

- **`app/main.py`:** creates the FastAPI application, configures CORS, mounts the API router under `/api/v1`, exposes `/health`, and rebuilds/hydrates the BM25 index from Pinecone data during startup when configured. It can warn when running without external keys.
- **`app/core/config.py`:** centralizes settings for model providers, Pinecone, retrieval tuning, rate limits, and SMTP. The walkthrough noted a Mistral pacing setting of `mistral_min_interval_seconds=1.1`.
- **`app/api/deps.py`:** implements a simple shared-key check using the `X-API-Key` header.
- **`app/models/schemas.py`:** defines Pydantic request and response models for chat, ingestion, RFP, battlecards, digests, and page context.

### 3.2 API routes

The walkthrough identified `app/api/routes.py` as the largest route module (approximately 783 lines in the reviewed snapshot).

| Route group | Endpoints / purpose |
|---|---|
| Core | `/ingest`, `/search`, `/chat`, `/feedback`, `/metrics` |
| Freshness | `/crawl` |
| RFP | `/rfp/analyze`, `/rfp/upload`, `/rfp/report` |
| Competitive intelligence | `/battlecard`, `/weekly-digest`, `/page-context` |
| Extension adapter | `/ext/chat`, `/ext/feedback`, `/ext/rfp`, `/ext/rfp-batch/{id}/{n}`, `/ext/rfp-report` |

The extension adapter accepts extension-oriented field names such as `chatInput`, `sessionId`, and `output`.

The described RFP extension flow parses an uploaded file, stores extracted requirements under `data/reports/{id}_reqs.json`, and accepts subsequent batch-analysis calls. XLSX, DOCX, and findings JSON outputs are written for the report flow. The walkthrough also noted a helper that strips en/em dashes from text.

## 4. Services

### 4.1 Retrieval and language models

| Module | Responsibility |
|---|---|
| `rag.py` | Coordinates intent detection, query rewriting, retrieval, grounding checks, and answer generation. |
| `llm.py` | Handles provider selection/fallback, request pacing, retries, exponential backoff, and jitter. |
| `prompts.py` | Holds support, page-context, and battlecard prompts, including strict grounding instructions. |
| `intent.py` | Uses rules for greeting detection and a small set of intent categories. |
| `embeddings.py` | Uses `mistral-embed` (1024 dimensions) with batches of 64; a hash-based fallback is described for offline mode. |
| `vectorstore.py` | Uses Pinecone when configured, with an in-memory cosine-similarity fallback. |
| `keyword_index.py` | Builds a BM25 index using `rank-bm25` to improve exact-term retrieval. |
| `chunker.py` | Uses 800-character chunks with 120-character overlap; the walkthrough notes that Markdown tables are kept together rather than split mid-table. |
| `md_loader.py` | Splits Markdown around headings and uses keywords from HTML-comment front matter to support BM25 retrieval. |

![Hybrid retrieval architecture: dense Pinecone search, BM25 lexical retrieval, RRF fusion, and grounded response](../assets/hybrid-retrieval-rrf.svg)

The diagram summarizes the retrieval stages described in this backend snapshot. It is an architecture view, not a benchmark result.

The RAG path is described as: detect intent → rewrite query → retrieve dense and BM25 candidates → fuse rankings with RRF → apply a grounding guard → generate an answer. When evidence is weak, the intended behavior is to say the information is not documented rather than invent an answer.

### 4.2 Session state and feedback

- **`memory.py`:** stores session history in an in-process dictionary.
- **`message_log.py`:** keeps a bounded recent Q&A ring buffer for feedback context.
- **`feedback.py`:** writes thumbs-up/down feedback to JSONL.
- **`notifications.py`:** sends downvote and crawl-change notifications through SMTP; without SMTP configuration, it logs/skips delivery.

These in-process stores are simple for a single-process prototype. They are not shared across multiple workers and are not durable session storage.

### 4.3 RFP engine

- **`rfp_parser.py`:** extracts candidate requirement lines from PDF, DOCX, XLSX, and plain text. The described heuristics include bullets, signal words, length bounds (12–500 characters), and deduplication.
- **`rfp_analyzer.py`:** evaluates requirements using retrieval and LLM-based steps. The walkthrough describes multiple calls per requirement: query rewriting (including decomposition for compound requirements), a structured verdict/judge, a PM-style response, and a gap explanation. If the LLM step fails, the intended result is a rerun/error warning rather than a fabricated Absent verdict.
- **`rfp_rules.yaml`:** editable rules for topics such as cloud EDR, XDR, MDM, ZTNA, and unsupported operating systems. The first matching rule is applied before LLM refinement, according to the walkthrough.
- **`rfp_report.py`:** generates an Excel requirement matrix and a Word narrative report.

RFP results are decision support. A reviewer must validate the evidence and wording before making customer or contractual commitments.

### 4.4 Competitive intelligence and crawling

- **`competitive.py`:** supports battlecard and weekly-digest functionality. Important provenance note: the original file in the RAR was reportedly zero bytes, so the reviewed version is a minimal reconstruction, not the original implementation.
- **`web_fetch.py`:** fetches and extracts text from competitor pages.
- **`crawler.py`:** crawls the documentation site, respects `robots.txt`, uses a 0.4-second delay, and has a stated maximum of 300 pages. The walkthrough notes Markdown table conversion.
- **`crawl_state.py`:** stores URL-to-hash/last-modified information in a JSON manifest and identifies new, changed, and removed pages.

Crawler and notification details were reviewed at docstring/structure level in parts; verify exact behavior with tests and runtime logs before treating every setting as a guaranteed operational property.

## 5. Scripts, sample knowledge base, and tests

### Scripts

| Script | Purpose |
|---|---|
| `scripts/crawl_docs.py` | Primary documentation knowledge-base loader. |
| `scripts/ingest_markdown.py` | Ingests supplementary Markdown while skipping cloud-document sources, as described in the walkthrough. |
| `scripts/reset_index.py` | Resets/wipes the Pinecone index. Use carefully; this is a destructive operation. |
| `scripts/seed.py` | Seeds sample data. |
| `scripts/demo_offline.py` | Runs an offline demonstration without external provider keys. |

### Sample knowledge base

The sanitized snapshot contains four fictional sample documents covering EPP deployment, policy, system requirements, and XDR alerts. Its README states that real copyrighted product documentation was intentionally excluded. These samples are for demonstrating structure and flow, not for representing a real vendor's specifications.

### Tests

The walkthrough identified three test files covering API behavior (health, authentication, ingestion, greetings, and feedback), crawler/RFP/report/Markdown-loader/website-only/battlecard behavior, and robots.txt handling. A test-file inventory is not itself a test result; record actual pass counts only from a reproducible test run and identify the exact commit/environment.

## 6. Design limitations and review findings

The following were called out during the backend walkthrough:

1. **In-process state:** session memory, message log, and BM25 state are process-local. A multi-worker deployment would need shared state/index coordination (for example, Redis or another shared service).
2. **Shared-key authentication:** a single `X-API-Key` is simple for a prototype but does not provide user-level authorization or fine-grained access control.
3. **Permissive CORS:** `*` should be restricted to approved origins before deployment.
4. **Container persistence:** report and feedback files written under `data/` can be lost when a container is replaced unless a persistent volume or external storage is configured.
5. **Docker build scope:** the described Dockerfile copies only `app/`; scripts and sample knowledge-base files are not included in the image by default.
6. **Extension feedback correlation:** the walkthrough identified that `/ext/feedback` creates a new random message ID, which may prevent feedback from being linked to the original answer. Verify/fix correlation before relying on feedback analytics.
7. **Model default:** the walkthrough flagged `gemini-1.5-flash` as an older default that should be checked against the provider's currently supported model list.
8. **Reconstructed competitive module:** `competitive.py` is a minimal reconstruction because the RAR's original file was empty. Do not describe it as a recovered original implementation.

## 7. Viva / technical discussion points

| Question | Answer grounded in this walkthrough |
|---|---|
| Which embedding model is used in this backend? | The backend walkthrough identifies Mistral `mistral-embed` at 1024 dimensions. Cohere was associated with an earlier n8n pipeline, not this backend snapshot. |
| Is Docker Compose included? | The walkthrough found a Dockerfile but no `docker-compose` file in this RAR. |
| What happens to local report files after a container restart? | Without a mounted persistent volume or external storage, files written inside the container may be lost when the container is replaced. |
| Is the memory shared between workers? | No; the described session memory and message log are in-process. |
| Is the RFP verdict fully automatic approval? | No. It is an evidence-based assessment that needs human review. |
| Is the competitive-intelligence implementation original? | Not fully: the reviewed `competitive.py` was reconstructed after the original RAR entry was found to be empty. |

## 8. Snapshot and publication notes

- This is a separate backend RAR walkthrough and should not be silently merged with findings from the earlier ZIP snapshot. File contents, test counts, and settings can differ between snapshots.
- Keep real product documentation, customer reports, credentials, internal URLs, and provider keys out of the public repository.
- The sample knowledge base is fictional and sanitized.
- Before claiming a feature is operational, capture a reproducible test, log, or demo for the exact commit.
- For a public portfolio, label features as **Implemented**, **Experimental**, **In progress**, or **Planned** based on evidence.

---
