# n8n Workflow Walkthroughs

This directory expands the five logical sub-flows described in the supplied June 2026 technical design into implementation-oriented walkthroughs.

> **Scope and evidence:** The source describes one 57-node n8n workflow containing five logical sub-flows. The walkthroughs below cover the nodes and behaviours explicitly identified in that TDD. They are **not** an exhaustive 57-row export-derived node inventory, and they are not live execution traces. The original workflow JSON is intentionally not published.

## Workflow map

| Walkthrough | Purpose | Main output |
|---|---|---|
| [01 — OneDrive Markdown ingestion](01-onedrive-markdown-ingestion.md) | Ingest managed supplementary Markdown documents | Chunked vectors with document provenance |
| [02 — Website ingestion](02-firecrawl-website-ingestion.md) | Crawl published product documentation through Firecrawl | Website chunks indexed in Pinecone |
| [03 — Chat, intent routing & RAG](03-chat-rag-routing.md) | Handle greetings, product questions, page context and retrieval | Conversational or structured answer |
| [04 — RFP document extraction](04-rfp-document-analysis.md) | Extract PDF, image and spreadsheet content for analysis | RFP summary, matching, gaps and risk flags |
| [05 — Feedback and review loop](05-feedback-review-loop.md) | Capture positive/negative feedback and route review | Feedback log, review queue and candidate vectors |

## Shared architecture

- **Orchestrator:** n8n Cloud.
- **Vector store:** one Pinecone index shared by the described ingestion and feedback paths.
- **Embeddings:** Mistral Cloud embeddings.
- **Primary chat model:** Mistral Cloud Chat Model.
- **Fallback chat model:** Gemma 4 31B through an OpenAI-compatible endpoint.
- **OCR:** Gemini API for image-based RFP extraction.
- **Search fallback:** Tavily.
- **Feedback persistence:** Google Sheets and reviewer email notification.

## Important design findings

1. OneDrive and website ingestion use different chunking configurations.
2. The supplied TDD reports intent-condition operator mismatches for competitor and RFP routing.
3. The same Pinecone index receives source-document vectors and positive-feedback vectors, without a described namespace/filter boundary.
4. A missing session ID falls back to a shared default memory key.
5. The described webhook entry points have no authentication configured.
6. Firecrawl and Gemini secrets were embedded in workflow configuration in the supplied source snapshot; never publish those values.
7. The described workflow has no node-level retry policy or global error workflow.

These are findings from the supplied TDD snapshot, not claims that the current deployed environment has been rechecked.

## Architecture timeline note

This n8n Cloud design is a distinct implementation snapshot from the later reviewed FastAPI + n8n archive documented in [Workflow Blueprints](../workflow-blueprints.md). Do not combine their node names, chunk sizes, routes, or deployment assumptions into one supposedly current architecture.

## Reusable n8n patterns researched

The project now includes a separate [n8n template pattern research guide](../n8n-template-pattern-research.md). It studies selected community workflows for idempotent vector re-ingestion, source-aware citations, session isolation, bounded retries, webhook authentication, deterministic QA gates and human approval. Each technique is mapped to this assistant with adoption notes and portability/security caveats.

These are recommendations until implemented and tested in the actual workflow. The guide credits the reference collection and links to the specific source templates.
