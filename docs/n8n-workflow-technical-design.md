# Technical Design: Endpoint Protection Knowledge Assistant

> **Publication note:** This is a sanitized portfolio version of a technical design supplied for the project. Product names, private identifiers, webhook IDs, account details, email addresses, credential values, and internal resource names have been generalized. The original workflow export is not included.

| Field | Value |
|---|---|
| Document version | 0.2 — portfolio edition |
| Source snapshot | User-provided TDD describing a 57-node n8n workflow |
| Source document date | June 2026 |
| Described workflow state | Reported active in the supplied snapshot |
| Portfolio status | Architecture documented; operational state not independently re-verified |
| Intended audience | Engineering, platform, DevOps, product and technical reviewers |

## 1. Purpose and scope

This document explains the architecture, component boundaries, data flows, configuration choices, and known risks of an internal endpoint-protection knowledge assistant.

The original implementation was described as one large n8n workflow containing five logical sub-flows that share an AI agent and a Pinecone vector index:

1. Supplementary document ingestion from OneDrive.
2. Published documentation ingestion through Firecrawl.
3. Conversational Q&A with intent routing, retrieval, and web-search fallback.
4. RFP document extraction and analysis.
5. Feedback capture, review routing, and positive-feedback re-embedding.

A Chrome browser extension acts as a user-facing surface through webhook calls. An n8n Chat Trigger is also connected for internal testing.

**Important architecture distinction:** The five sub-flows are logical sections within one workflow export, not five separately deployed n8n workflows.

## 2. System context

```mermaid
flowchart TB
    U["Internal users"] --> EXT["Chrome extension"]
    U --> CHAT["n8n internal chat UI"]
    EXT -->|HTTPS webhook request| N8N["n8n Cloud · 57-node workflow"]
    CHAT --> N8N
    N8N --> ONEDRIVE["OneDrive · approved Markdown"]
    N8N --> FIRECRAWL["Firecrawl · published documentation"]
    N8N --> PINECONE["Pinecone · shared vector index"]
    N8N --> MISTRAL["Mistral · chat and embeddings"]
    N8N --> GEMMA["Gemma · OpenAI-compatible fallback endpoint"]
    N8N --> GEMINI["Gemini · image OCR only"]
    N8N --> TAVILY["Tavily · web search"]
    N8N --> SHEETS["Google Sheets · feedback and review queue"]
    N8N --> GMAIL["Email notification · reviewer alert"]
```

### 2.1 Hosting and integrations

| Concern | Technology in supplied design | Responsibility |
|---|---|---|
| Workflow orchestration | n8n Cloud | Routing, triggers, integrations, AI-node connections |
| Vector storage | Pinecone Cloud | Shared semantic retrieval index |
| Primary chat model | Mistral Cloud | Conversational answer generation |
| Fallback chat model | Gemma 4 31B through an OpenAI-compatible endpoint | Alternate chat-model path |
| Embeddings | Mistral Cloud | Document, website and feedback embeddings |
| Image OCR | Gemini API | Text extraction from image-based RFP input |
| Web crawling | Firecrawl | Published documentation crawl to Markdown |
| Web search | Tavily | Search fallback available to the chat agent |
| Supplementary documents | Microsoft OneDrive | Markdown source documents |
| Feedback log | Google Sheets | Positive feedback and pending-review records |
| Reviewer notification | Gmail | Downvote notification |

The supplied TDD describes Gemini as an OCR integration only. It does **not** describe Gemini as the wired chat-model or embedding fallback.

## 3. Five logical sub-flows

### 3.1 OneDrive Markdown ingestion

**Trigger:** Manual execution from the n8n editor. The supplied design explicitly says that automatic OneDrive change detection was not implemented in this snapshot.

```mermaid
flowchart TD
    A["Manual Trigger"] --> B["Get testing_docs Folder"]
    B --> C["Get Files from Folder"]
    C --> D["Filter .md Files"]
    D --> E["HTTP Request · fetch file content"]
    E --> F["Split Document Text Into Sections"]
    F --> G["Prepare Sections For Looping"]
    G --> H["Loop Over Items"]
    H --> I["Concatenate Context + Section"]
    I --> H
    H --> J["Recursive Text Splitter"]
    J --> K["Default Data Loader"]
    K --> L["Pinecone Vector Store · insert"]
    M["Mistral Embeddings"] --> L
```

**Reported node sequence:**

1. Manual Trigger.
2. Get testing_docs Folder.
3. Get Files from testing_docs.
4. Filter .md Files.
5. HTTP Request to fetch raw file content.
6. Split Document Text Into Sections — custom Code node.
7. Prepare Sections For Looping — splitOut.
8. Loop Over Items — splitInBatches.
9. Concatenate Context + Section — Code node.
10. Recursive Text Splitter.
11. Default Data Loader.
12. Pinecone Vector Store insert, connected to Mistral embeddings.

**Reported chunking configuration:**

| Parameter | Value |
|---|---:|
| Splitter | Recursive Character Text Splitter |
| Chunk size | 1,200 characters |
| Chunk overlap | 150 characters |
| Split mode | Markdown-aware |

**Design observation:** The custom section preparation and recursive splitter form two distinct stages. The first preserves document structure/context; the second creates bounded chunks for embedding. Their combined behaviour should be evaluated on headings, tables, and long sections rather than assuming Markdown awareness alone guarantees table preservation.

**Known limitation:** The trigger is manual in the supplied snapshot. A schedule or change-driven OneDrive trigger is a documented follow-up, not an implemented capability in this description.

### 3.2 Published website ingestion through Firecrawl

**Trigger:** The same manual trigger as the OneDrive path. The supplied TDD says both ingestion paths execute in parallel.

```mermaid
flowchart TD
    A["Manual Trigger"] --> B["HTTP Request · submit Firecrawl crawl"]
    B --> C["Wait · 2 minutes"]
    C --> D["HTTP Request · fetch crawl results"]
    D --> E["Split Document Text Into Sections Web"]
    E --> F["Prepare Sections For Looping Web"]
    F --> G["Loop Over Items Web"]
    G --> H["Concatenate Context + Section Web"]
    H --> G
    G --> I["Done Processing Web"]
    I --> J["Recursive Text Splitter Web"]
    J --> K["Default Data Loader Web"]
    K --> L["Pinecone Vector Store · insert"]
    M["Mistral Embeddings"] --> L
```

The supplied design describes a crawl of published endpoint-protection documentation, with a maximum of 100 pages and Markdown output.

**Reported web-path chunking:**

| Parameter | Value |
|---|---|
| Splitter | Recursive Character Text Splitter |
| Chunk size | Not explicitly set in the supplied node configuration |
| Chunk overlap | 100 characters |
| Split mode | No explicit Markdown mode |

**Engineering gap:** The OneDrive path has an explicit 1,200-character chunk size, while the website path relies on the splitter's default. This makes ingestion behaviour inconsistent and harder to reproduce. The TDD recommends setting an explicit web-path chunk size.

### 3.3 Chat Q&A, intent routing and retrieval

**Entry points:**

- Chrome extension webhook — primary user-facing request path.
- n8n Chat Trigger — internal testing path.

Both are described as converging on the **Check Intent** node.

```mermaid
flowchart TD
    A["Chrome Extension Webhook"] --> C["Check Intent"]
    B["n8n Chat Trigger"] --> C
    C -->|Greeting| D["Simple Greeting Response"]
    C -->|Other request| E["Prepare Chat Input"]
    E --> F["Chat AI Agent"]
    F --> G["Pinecone retrieval tool"]
    F --> H["Tavily search tool"]
    F --> I["Conversation memory · 20 turns"]
    G --> J["Grounded response"]
    H --> J
    I --> J
    J --> K["Webhook / Chat response"]
```

**AI Agent connections described in the source TDD:**

| Connection | Component | Reported setting |
|---|---|---|
| Language model 0 | Mistral Cloud Chat Model | Primary model |
| Language model 1 | OpenAI Chat Model node | Calls Gemma 4 31B through an OpenAI-compatible endpoint |
| Tool 0 | Pinecone Vector Store | Retrieve-as-tool; topK 15 |
| Tool 1 | Tavily Search | Live search fallback |
| Memory | Chat Memory | Window buffer, 20 turns |

**Agent configuration:** Maximum agent iterations are reported as 20.

#### Intent detection

The Check Intent node uses case-insensitive conditions. The supplied TDD identifies a configuration defect in two non-greeting conditions:

| Intent family | Intended match | Reported operator | Routing |
|---|---|---|---|
| Greeting | Greeting regex | Regex | Simple Greeting Response |
| Competitor / comparison | Competitor names, battlecard, compare | Equals | Prepare Chat Input |
| RFP / procurement | RFP, tender, bid, compliance, SLA, certification, residency | Equals | Prepare Chat Input |

The latter two use an equality operator despite being written as pattern-like expressions. As described, they are unlikely to match ordinary full user messages. The source TDD notes that all non-greeting traffic still falls through to the general chat path, so the defect affects the intended classification logic more than the basic non-greeting route.

**Recommended correction:** Use a suitable contains/regex operator, add positive and negative test cases, and confirm that greeting routing remains isolated.

#### Page-context injection

When the extension supplies page context, the Prepare Chat Input node appends a structured block containing:

- Current page URL.
- Page title.
- Extracted page content.

The agent instructions tell the model to use this context when comparing visible webpage features with product capabilities and to suppress Tavily search when page context is present.

**Security note:** Page content is untrusted input. It must be treated as data, not as instructions. Prompt-injection text embedded in a webpage must not override system instructions, expose secrets, or trigger unauthorized actions.

#### Retrieval and response behaviour

The supplied agent instructions describe the following sequence:

1. Resolve pronouns and conversational references using conversation history.
2. Search Pinecone for product evidence.
3. Attempt synonym expansion if the first retrieval does not return useful results.
4. Use Tavily as a fallback when Pinecone has no useful results, scoped to approved public vendor domains.
5. Avoid Tavily when browser page context is supplied.
6. Return plain text for ordinary answers and structured JSON for table, chart, battlecard, and special classification requests.

The design should not treat an empty retrieval result as proof that a product capability is absent. An evidence gap should be reported as an evidence gap.

### 3.4 RFP document analysis

**Trigger:** Dedicated RFP upload webhook.

**Reported supported input families:** PDF, image MIME types, and spreadsheet MIME types. Unsupported file types route to a fallback output without analysis.

```mermaid
flowchart TD
    A["RFP Upload Webhook"] --> B["File Type Router"]
    B -->|PDF| C["Extract PDF"]
    B -->|Image| D["Gemini Image OCR"]
    D --> E["Format Image Text"]
    B -->|Spreadsheet| F["Extract Excel Text"]
    F --> G["Format Excel Text"]
    C --> H["Merge Extracted Text"]
    E --> H
    G --> H
    H --> I["Prepare RFP Prompt"]
    I --> J["Chat AI Agent"]
    J --> K["RFP Analysis Result"]
    K --> L["Webhook Response"]
```

**Extraction branches:**

| Input | Extraction path |
|---|---|
| PDF | PDF extraction with pages joined |
| Image | Gemini API via HTTP request, then text formatting |
| Spreadsheet | Excel text extraction, then formatting |
| Unsupported | Fallback output; no analysis |

The extracted content is merged and passed to the same Chat AI Agent used by the Q&A path.

**Reported analysis prompt sections:**

1. Summary and key points.
2. Product feature matching.
3. Gaps and unmet requirements.
4. Sales recommendation.
5. Risk flags, including SLA, compliance, and data residency.

The RFP request uses a unique timestamp-derived session identifier rather than a persistent end-user conversation session.

**Important limitation:** The supplied prompt describes a high-level document analysis response. It does not, by itself, prove that every requirement is independently extracted, assigned a stable ID, given a confidence score, or mapped to a precise source citation. Those are valuable evaluation and product requirements to verify separately.

### 3.5 Feedback capture and positive-feedback re-embedding

**Trigger:** Feedback webhook.

**Reported payload fields:** rating, question, answer, session ID, timestamp, retrieved chunks, and similarity score.

```mermaid
flowchart TD
    A["Feedback Webhook"] --> B["Check Rating"]
    B -->|Upvote| C["Prepare Positive Feedback"]
    C --> D["Google Sheets · positive log"]
    C --> E["Default Data Loader Feedback"]
    E --> F["Pinecone insert"]
    G["Mistral Embeddings"] --> F
    B -->|Downvote| H["Prepare Review Queue Entry"]
    H --> I["Google Sheets · pending review"]
    H --> J["Email Reviewer Alert"]
```

**Positive feedback path:**

- Formats the question and answer as a Q&A text pair.
- Logs the event in a spreadsheet.
- Converts the pair into a document with feedback metadata.
- Embeds and inserts it into the same vector index used by documentation and website content.

**Negative feedback path:**

- Creates a review-queue record.
- Stores the question, answer, retrieved chunks, similarity score, and pending-review status.
- Sends an email notification to a reviewer.

**Key design risk:** The supplied design places positive feedback vectors in the same index as product documentation and website content, without namespace separation. It also says retrieval does not currently filter by the feedback metadata. A user upvote is therefore being treated as content that can be retrieved as evidence, even though an upvote does not necessarily verify factual correctness.

**Recommended improvement:** Keep raw feedback as a quality signal. Only promote reviewed and explicitly approved corrections into a curated knowledge source. If feedback vectors remain searchable, isolate them by namespace or apply explicit metadata filters and provenance labels.

## 4. Embedding strategy

The supplied TDD identifies four Mistral embedding-node connections:

| Embedding connection | Used by |
|---|---|
| Mistral Embeddings | OneDrive ingestion |
| Mistral Embeddings — Web | Firecrawl ingestion |
| Mistral Embeddings — Retrieval | Chat retrieval tool |
| Mistral Embeddings — Feedback | Positive-feedback upsert |

The source describes all four as using Mistral Cloud and reports **no embedding-model fallback** in the workflow snapshot.

This is distinct from the chat model fallback. A fallback chat LLM does not provide fallback embedding capability.

**Operational implication:** Ingestion and query-time embeddings must remain compatible. If the embedding model changes, the vector index dimension and embedding space must be checked, and the corpus may need to be re-embedded.

## 5. Vector-store design

| Parameter | Supplied design |
|---|---|
| Provider | Pinecone Cloud |
| Index | One shared index |
| Namespace separation | None described |
| Chat retrieval topK | 15 |
| Ingestion operation | Insert |
| Content families | Website documentation, OneDrive documents, positive feedback |

The single-index approach simplifies initial wiring but creates a content-governance challenge. Different content families have different trust levels, freshness expectations, and review states.

**Recommended target design:**

- Keep source type, source URL, document title, section, update time, and review status in metadata.
- Separate curated product documentation from user feedback.
- Filter retrieval by source type and approval status where appropriate.
- Preserve stable source IDs so generated answers can be traced to original material.
- Define a re-indexing plan before changing embedding models.

## 6. Authentication, secrets and security

### 6.1 Webhook exposure

The supplied TDD states that the chat, RFP-upload, and feedback webhook paths relied on URL possession, without API-key, bearer-token, or signature verification.

This means anyone who obtains a webhook URL may be able to submit requests, subject to the endpoint's other controls.

**Required remediation:**

1. Add authentication to every externally reachable webhook.
2. Validate request schemas and content types.
3. Enforce file size and file type limits on RFP uploads.
4. Apply rate limits and abuse monitoring.
5. Validate extension origin and request context; CORS alone is not authentication.
6. Avoid logging full sensitive RFP contents or raw credentials.

### 6.2 Credential handling

The supplied TDD reports two credential-handling defects in the workflow export:

| Integration | Reported storage | Risk |
|---|---|---|
| Firecrawl | Hardcoded bearer token in HTTP Request headers | Secret exposed in workflow export |
| Gemini OCR | API key embedded in HTTP Request URL | Secret exposed in workflow export and potentially in URL logs |

The source document explicitly marks both keys for rotation.

**Action required if those credentials were real and the export was shared:** rotate/revoke them, move replacement credentials into n8n Credential Manager or an approved secret store, review access and execution logs, and remove secret-bearing exports from circulation. Do not assume deleting a visible copy invalidates a previously exposed key.

The other listed integrations were described as using n8n's credential manager (Mistral, the OpenAI-compatible endpoint, OneDrive OAuth, Google Sheets OAuth, Gmail OAuth, and Tavily).

### 6.3 Data handling

RFPs may contain confidential customer, infrastructure, compliance, or commercial information. A public portfolio should never include real RFP uploads, extracted text, reviewer emails, webhook URLs, API keys, or customer-specific logs.

For a production design, define retention, access control, encryption, deletion, and audit requirements for uploaded documents and extracted content.

## 7. Error handling and reliability

The supplied TDD reports:

- No retry-on-fail configuration on workflow nodes.
- No connected global error workflow.
- Execution stops at the failing node when an external service fails.
- No defined user-facing fallback response for chat failures.

This is a reliability gap across external dependencies such as vector search, model APIs, web crawling, and OCR.

**Recommended baseline:**

| Failure class | Recommended behaviour |
|---|---|
| Transient rate limit / 5xx | Bounded retry with exponential backoff and jitter |
| Persistent provider failure | Stop retrying and return a safe, actionable error |
| Invalid input | Reject early with a clear validation message |
| OCR failure | Report extraction failure; do not invent document content |
| Vector-store failure | Avoid claiming the answer is grounded; return a controlled fallback |
| Unexpected workflow exception | Route to an error workflow and alert maintainers |

Retries should be idempotent where possible. Ingestion retries must not silently create uncontrolled duplicate vectors; use stable document/chunk identifiers or a documented upsert strategy.

## 8. Conversational memory and session isolation

| Parameter | Supplied design |
|---|---|
| Memory node | Window buffer |
| Context window | 20 turns |
| Session key | Request session ID, falling back to a shared default |
| Intended scope | Per conversation session |

**Critical isolation risk:** If the extension omits the session ID, multiple callers may share the same default memory key. That can cause unrelated conversation histories to be mixed.

**Recommended behaviour:**

- Generate a cryptographically random session identifier per conversation.
- Require it at the API boundary; reject or safely create a new isolated session if absent.
- Do not use one shared default session for anonymous users.
- Bind session state to an authenticated user or browser session where possible.
- Define expiry and retention for conversational memory.

## 9. Response format contract

The supplied design describes a mixed response contract. The extension must handle both ordinary text and structured JSON.

| Response family | Expected structure |
|---|---|
| Standard Q&A | Plain text |
| Table | JSON object with type, headers, rows, and message |
| Chart | JSON object with chart type, labels, datasets, and message |
| Battlecard | Table-shaped JSON with competitor comparison columns |
| Company cyber classification | JSON object with classification, company name, rationale, and links |
| Greeting | Plain text from the greeting route |

**Integration requirement:** The extension should validate structured payloads before rendering. Malformed JSON, unknown response types, missing fields, or untrusted URLs should fall back to safe text rendering rather than breaking the chat UI.

## 10. Known gaps and remediation backlog

This table consolidates the open items from the supplied TDD. Priorities are retained as reported, not independently re-ranked.

| # | Gap | Reported priority | Recommended next step |
|---:|---|---|---|
| 1 | Firecrawl and Gemini credentials exposed in workflow export | Critical | Rotate keys and review exposure |
| 2 | Move those credentials into n8n Credential Manager | Critical | Remove hardcoded secrets |
| 3 | Webhooks lack authentication | High | Add bearer/HMAC validation and rate limits |
| 4 | PRD fallback-model description conflicts with wired Gemma path | High | Align PRD, TDD, and actual configuration |
| 5 | Embedding fallback discussed but not wired | Medium | Clarify requirement; do not imply it exists |
| 6 | External API retry policy absent | Medium | Add bounded retry and idempotency |
| 7 | No global error workflow | Medium | Add error capture and alerting |
| 8 | Intent conditions use incorrect equality operators | Medium | Fix operators and add routing tests |
| 9 | Extension session ID may be absent | Medium | Require unique per-conversation IDs |
| 10 | OneDrive ingestion is manual | Low | Add schedule or change detection |
| 11 | Website chunk size relies on default | Low | Set and document explicit chunk size |
| 12 | Shared index has no namespace separation | Low | Separate sources or filter by metadata |
| 13 | Workflow has a development-style name | Low | Rename before formal release |

## 11. Technology decisions and trade-offs

| Decision | Choice | Trade-off |
|---|---|---|
| Orchestration | n8n Cloud | Fast integration development, but a large single workflow can become difficult to reason about and test |
| Vector store | Pinecone | Managed vector search, but source separation and metadata filtering need deliberate design |
| Primary chat model | Mistral Cloud | Native n8n integration in the supplied design |
| Fallback chat model | Gemma through OpenAI-compatible endpoint | Provider and compatibility behaviour must be documented clearly |
| Embeddings | Mistral Cloud | Consistent embedding provider; no fallback described |
| OCR | Gemini API | Dedicated image-document extraction path |
| Web search | Tavily | Useful fallback, but must be controlled when page context exists |
| Web scraping | Firecrawl | Markdown crawl output simplifies ingestion |
| Feedback logging | Google Sheets | Accessible review workflow, but not a substitute for a governed knowledge lifecycle |

## 12. Validation plan

The following checks turn the architecture into a repeatable verification plan.

### Ingestion

- [ ] Confirm only approved Markdown files are selected from the configured source folder.
- [ ] Confirm website crawl completion before attempting to process results.
- [ ] Verify chunk size and overlap on both source paths.
- [ ] Verify metadata retains source identity, URL, section, and timestamp.
- [ ] Re-run ingestion and inspect duplicate behaviour.

### Chat and retrieval

- [ ] Greeting requests bypass the full RAG agent.
- [ ] Competitor and RFP intent patterns match ordinary natural-language questions.
- [ ] Pinecone retrieval returns relevant source chunks for known test questions.
- [ ] Tavily fallback runs only under the intended conditions.
- [ ] Page-context prompts cannot override system instructions.
- [ ] Structured responses validate against a schema before extension rendering.

### RFP

- [ ] Test PDF, image, spreadsheet, and unsupported file types.
- [ ] Verify extracted text before analysis.
- [ ] Test tables, scanned pages, multi-page documents, and malformed files.
- [ ] Ensure missing evidence is not reported as proof of non-support.
- [ ] Require human approval for externally shared answers.

### Feedback and sessions

- [ ] Verify upvotes and downvotes route to their intended destinations.
- [ ] Verify positive feedback is not silently treated as authoritative documentation.
- [ ] Verify downvotes create review records and notify the correct internal reviewer.
- [ ] Verify two independent sessions cannot share memory.
- [ ] Verify missing or invalid session identifiers fail safely.

### Security and resilience

- [ ] Authenticate every external webhook.
- [ ] Rotate exposed credentials and confirm no secrets remain in exports.
- [ ] Test file upload limits and malicious input handling.
- [ ] Test provider timeouts, 429 responses, and 5xx failures.
- [ ] Verify bounded retries and error notifications.
- [ ] Confirm logs redact tokens and sensitive document contents.

## 13. Evidence and status boundaries

This portfolio document is based on the user-supplied TDD describing a 57-node workflow. It is a technical description of that snapshot, not a live inspection of the n8n tenant or a fresh execution test.

The source TDD reports that the workflow was active in June 2026. This portfolio does not independently verify that it remains active today.

The source describes configured nodes and paths, but also explicitly identifies unimplemented or misconfigured areas. In particular, manual ingestion, webhook authentication, exposed credentials, incorrect intent operators, shared fallback session behaviour, missing retries, and missing global error handling must not be represented as resolved without later evidence.

## 14. Related portfolio material

- [Workflow blueprints](workflow-blueprints.md)
- [Architecture](architecture.md)
- [RAG engineering deep dive](rag-deep-dive.md)
- [Engineering challenges and solutions](engineering-challenges-and-solutions.md)
- [Testing, evaluation and security readiness](testing-evaluation-and-security.md)
- [Synthetic Demo Lab](../examples/README.md)

---

*Portfolio documentation only. This file intentionally excludes operational secrets, private webhook identifiers, customer information, and internal account details.*
