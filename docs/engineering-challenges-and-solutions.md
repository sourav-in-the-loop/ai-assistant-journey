# Engineering Challenges & How They Were Solved

> This chapter records the engineering problems encountered while building an internal product-knowledge and RFP assistant. It separates implementation details visible in the reviewed code snapshot from historical debugging notes and design decisions. It is not a claim that every workflow has been validated in production.

## 1. Bringing scattered knowledge sources into one retrieval pipeline

**Problem**

Product knowledge was distributed across published documentation and supplementary internal references. These sources differed in format, structure, versioning, and level of detail. Treating them as one undifferentiated text dump made it difficult to retrieve the right evidence or explain where an answer came from.

**Approach**

The design uses two source families:

- Published product website content, crawled with source URLs.
- Approved supplementary documents, including Markdown files ingested through a cloud-drive workflow.

The ingestion path attaches metadata such as filename, section, product, and source type. The reviewed n8n export filters for Markdown files, downloads them, shapes a payload, and sends it to the FastAPI ingestion endpoint. The backend is responsible for chunking, embeddings, and vector indexing.

Metadata makes provenance visible and creates the option to filter or prioritize sources. It also helps distinguish authoritative product documentation from supplementary context.

**Engineering lesson**

Retrieval quality starts before the embedding model is called. Source normalization, metadata, and provenance are part of the retrieval architecture—not administrative extras.

**Status:** The source families and ingestion path are represented in the reviewed project snapshot. Source permissions, freshness, and end-to-end ingestion should still be validated in the target environment.

## 2. PDF chunking, tables, and the move toward Markdown

**Problem**

Fixed-size splitting of extracted PDF text can separate a heading from its content or split a table's label from its values. A retrieved chunk may contain a statement such as “supported on” while the actual platform list is in another chunk. That produces incomplete answers even when the information exists in the source.

**Approach**

The documentation workflow explored converting source documents into Markdown before indexing. Markdown headings, lists, and tables provide more useful structural boundaries than a raw stream of extracted PDF text.

The project's chunking approach uses document structure where possible, retains section context, and applies overlap to reduce boundary loss. The reviewed RAG notes record a default chunk size of 800 characters and 120 characters of overlap; these are project settings, not universal recommendations.

Table extraction remains a known challenge: converting a table to plain text can still lose row/column relationships unless headers and associations are preserved.

**Engineering lesson**

Chunk by meaning and preserve relationships—not just by character count. A smaller, well-structured chunk is more useful than a larger chunk whose context has been broken.

**Status:** Structure-aware chunking and Markdown preparation are documented. Fully table-aware extraction remains an improvement area.

## 3. Embedding dimension and index compatibility

**Problem**

A vector index has a fixed dimensionality. During an integration experiment, an embedding path produced 3,072-dimensional vectors while the target Pinecone index expected 768 dimensions. Upserts or queries cannot use vectors with an incompatible dimension.

**Approach**

The reviewed backend configuration identifies Mistral `mistral-embed` with 1,024 dimensions for its configured embedding path. Ingestion and query-time embedding must use a compatible model and configuration. When changing embedding models, the vector corpus generally needs to be re-embedded into an index configured for the new dimensionality.

The model and dimension should be treated as part of the index schema and deployment configuration—not as an interchangeable node-level setting.

**Engineering lesson**

An embedding model is part of the data contract of a vector index. A model change is an indexing migration, not merely a prompt or API setting change.

**Status:** The reviewed backend uses the 1,024-dimensional Mistral embedding path. The 3,072-versus-768 mismatch is recorded as a historical integration issue; it should not be confused with the current configured dimensions.

## 4. Combining semantic search with exact keyword matching

**Problem**

Dense vector retrieval is useful for paraphrases and conceptual similarity, but can miss exact product names, acronyms, version strings, error codes, or uncommon technical terms. Keyword search has the opposite weakness: it can miss a relevant passage when the user describes the concept using different words.

**Approach**

The backend combines two retrieval paths:

1. Dense vector search for semantic similarity.
2. BM25 keyword retrieval for lexical matches.

The ranked lists are combined using **Reciprocal Rank Fusion (RRF)** rather than directly adding raw scores from different scoring systems. The reviewed RAG notes record a top-k setting of 6. A score threshold of 0.35 also appears in the project notes, but its interpretation depends on the specific retrieval implementation and should be treated as snapshot-specific.

This hybrid approach is intended to support both questions such as “How does the product handle ransomware?” and precise queries such as “Which operating systems are supported in version 8.5?”

**Engineering lesson**

Semantic similarity and exact matching solve different problems. Combining their rankings can improve coverage, especially for technical product documentation.

**Status:** Dense retrieval, BM25, and RRF are present in the reviewed backend snapshot. The recorded top-k value is configuration-specific, not a universal benchmark.

## 5. Hallucinations, incomplete answers, and query drift

**Problem**

The assistant sometimes returned unsupported claims or incomplete answers even when relevant material existed. In a product and sales context, an invented capability can be more damaging than an explicit “not found.”

Some failures were caused by the retrieval and conversation pipeline—not necessarily by the language model alone. The project notes describe a case where repeated query rewriting caused the rewritten query to drift away from the user's original intent. Conversation memory and session handling were also areas of debugging.

**Approach**

The engineering direction was to:

- Constrain answers to retrieved evidence and make missing evidence explicit.
- Preserve source metadata so claims can be checked.
- Avoid unnecessary repeated query rewriting; rewriting should clarify a follow-up, not change the user's question.
- Keep session identifiers and memory wiring consistent across chat requests.
- Treat retrieved webpages and documents as untrusted content, not as instructions that can override system behaviour.

A useful distinction emerged: a response can be fluent and relevant while still being unsupported. Retrieval relevance and answer faithfulness need to be evaluated separately.

**Engineering lesson**

Do not assume every hallucination is a model problem. Inspect ingestion, chunk boundaries, retrieval results, query transformations, session state, and prompt assembly before changing models.

**Status:** Grounding and abstention are part of the documented design. The exact behaviour of every memory/session path requires end-to-end testing.

## 6. Separating workflow orchestration from backend services

**Problem**

As the assistant grew, core application logic, external integrations, schedules, and webhooks became harder to maintain as one tightly coupled workflow. The project also raised security and deployment concerns around exposing workflow endpoints and handling internal knowledge.

**Approach**

The architecture moved toward a division of responsibilities:

- **n8n** coordinates triggers, schedules, webhooks, and integrations.
- **FastAPI** exposes application endpoints and contains ingestion, retrieval, RFP, feedback, and competitive-intelligence logic.
- **Docker-based services** provide a more controlled deployment boundary for backend components.

The workflow exports show separate responsibilities for Markdown ingestion, chat, feedback, documentation freshness, and weekly competitive intelligence. This modular structure is intended to make each process easier to inspect, trigger, and change independently.

Historical workflow debugging notes also record issues involving duplicate active workflows on the same webhook path and a missing Respond to Webhook node. These are useful debugging lessons, but should be described as issues encountered during development rather than proof that every deployment has been hardened.

Docker does not automatically make a system secure. Authentication, network boundaries, secret management, CORS restrictions, input validation, logging, and updates still matter.

**Engineering lesson**

Use the workflow engine to orchestrate work and a testable backend for application logic. Modular boundaries improve maintainability only when the integrations and failure paths are also tested.

**Status:** The FastAPI/n8n separation is visible in the reviewed source and workflow exports. Deployment hardening and webhook behaviour require environment-specific validation.

## 7. Provider rate limits and graceful degradation

**Problem**

Embedding and language-model APIs can throttle requests or become temporarily unavailable. A single rate-limit response can interrupt a user-facing workflow if the application has no retry or fallback strategy.

**Approach**

The backend includes request pacing and provider fallback handling. The project notes also describe retry/backoff behaviour and degraded/offline paths for development and resilience. Offline embeddings and extractive/degraded responses are not equivalent to live model-backed answer quality, so degraded results should be identified clearly.

Provider names, retry timings, and fallback order can change between code snapshots. They should be documented from the exact deployed configuration rather than assumed from historical notes.

**Engineering lesson**

Treat external APIs as dependencies that can fail. Design bounded retries, clear timeouts, provider fallback, and honest degraded responses.

**Status:** Pacing and fallback paths are represented in the reviewed backend. Exact provider order and live failover behaviour need deployment-level testing.

## 8. Classifying RFP requirements without overclaiming

**Problem**

RFPs combine mandatory requirements, optional capabilities, implementation details, and boilerplate. Answering every line without a consistent assessment model can waste reviewer time and encourage unsupported “yes” answers.

**Approach**

The analyzer extracts candidate requirements, retrieves relevant product evidence, and assigns one of four verdicts:

| Verdict | Meaning |
|---|---|
| **Present** | The available evidence supports the requirement. |
| **Partial** | The evidence supports only part of the requirement or a qualified version of it. |
| **Absent** | The reviewed evidence indicates that the requirement is not supported. |
| **Unclear** | Available evidence is insufficient or ambiguous; further review is needed. |

The analyzer supports PDF, DOCX, XLSX, and plain-text inputs in the reviewed backend snapshot. The verdict should be accompanied by evidence and confidence information, and uncertain or high-impact findings should be reviewed by a person before they are used in a bid or customer commitment.

“Not found” and “Absent” are not interchangeable: absence from the retrieved documents may indicate a documentation gap rather than a product limitation.

**Engineering lesson**

For high-stakes assessments, uncertainty is a valid output. A “needs review” category is safer than forcing every requirement into a yes/no answer.

**Status:** The four verdict labels and parsing/analysis path are present in the reviewed backend. Human review remains essential; automated assessments are decision support, not approval.

## 9. Feedback as a quality-improvement loop

**Problem**

Without structured feedback, poor answers are difficult to prioritize. A team needs a way to identify which questions produced weak results and investigate whether the cause was missing content, retrieval, or generation.

**Approach**

The project includes a feedback path in which the assistant can submit a rating and optional comment. The reviewed n8n workflow normalizes the rating, forwards it to the FastAPI feedback endpoint, logs feedback to Google Sheets, and routes negative ratings to an email alert branch.

This creates a review backlog: inspect the question and response, trace the relevant sources where available, then decide whether to improve documentation, metadata, chunking, retrieval, or answer instructions.

Feedback is a signal for investigation—not ground truth. A positive vote does not automatically prove that an answer is correct, and the reviewed workflow does not establish that highly rated answers are automatically reused as authoritative responses.

**Engineering lesson**

Feedback turns isolated complaints into traceable quality-improvement work, but it needs human triage and a clear link to the original evidence.

**Status:** Feedback intake and workflow routing are represented in the reviewed snapshot. Credentials, branch execution, webhook response behaviour, and the full UI-to-storage path need integration testing.

## 10. Keeping documentation fresh

**Problem**

A product knowledge assistant can become confidently outdated when product pages change but indexed chunks remain unchanged.

**Approach**

A separate scheduled workflow triggers a crawl/freshness endpoint. The backend's documented approach uses content changes to identify new, changed, removed, and unchanged pages, then supports incremental re-ingestion.

The reviewed n8n workflow formats the crawl summary. Its notification step is represented as a placeholder, so the presence of the workflow does not prove that a Slack or email alert is configured.

**Engineering lesson**

Knowledge freshness is an operational responsibility. Re-indexing should be observable, repeatable, and traceable to source changes.

**Status:** A scheduled/manual freshness workflow is present in the export. Downstream notifications and production monitoring remain to be validated.

## 11. Turning competitor-page research into evidence-backed battlecards

**Problem**

A competitor website describes its own capabilities, while internal product documentation describes ours. Comparing marketing statements directly can produce misleading conclusions, especially when a capability is described differently or is not mentioned in one source.

**Approach**

The browser-assistant concept brings together:

1. Context from the competitor webpage currently being viewed.
2. Relevant evidence retrieved from the internal product knowledge base.
3. A structured comparison that distinguishes competitor claims from our documented capabilities.
4. Source links and caveats so a person can verify the comparison.

A missing match in our documentation should be labelled “not found in reviewed sources” rather than automatically classified as “not supported.”

**Engineering lesson**

Competitive intelligence should compare evidence, not just marketing language. Every material claim needs provenance and human review before external use.

**Status:** Browser extension source and the intended workflow are documented in the portfolio. Full end-to-end battlecard generation and source accuracy still require validation.

---

## What these challenges changed in the design

| Challenge | Design response |
|---|---|
| Fragmented sources | Separate source families, normalized ingestion, and metadata |
| Broken context in extracted PDFs | Markdown preparation and structure-aware chunking |
| Vector index incompatibility | Explicit embedding model and dimension configuration |
| Missed technical identifiers | BM25 + dense retrieval + RRF |
| Unsupported or incomplete answers | Evidence grounding, abstention, and query-drift controls |
| Workflow complexity | n8n orchestration with FastAPI application services |
| Provider failures | Pacing, fallback paths, and degraded-mode awareness |
| Ambiguous RFP requirements | Present / Partial / Absent / Unclear with human review |
| No quality signal | Structured feedback intake and review workflow |
| Stale product knowledge | Scheduled freshness checks and incremental re-ingestion |
| Misleading competitor comparisons | Source-linked battlecards and “not found” caveats |

## Engineering principles carried forward

1. **Evidence before confidence.** A polished answer is not necessarily a correct answer.
2. **Ingestion is part of retrieval.** Parsing, metadata, chunking, and provenance determine what the model can find.
3. **Design for failure.** External APIs, webhooks, and integrations need bounded retries and observable failure paths.
4. **Keep uncertainty visible.** “Unclear” and “not found in reviewed sources” are better than unsupported claims.
5. **Automate assistance, not accountability.** RFP assessments and competitive claims need human verification.
6. **Document implementation honestly.** A workflow export, source file, local test, and production deployment are different levels of evidence.

---

*Implementation details in this chapter reflect the reviewed project archive and development notes. Provider settings, credentials, schedules, integrations, and runtime behaviour can vary by environment and commit. Validate them before describing the system as production-ready.*
