# n8n Workflow Deep Dive

> A source-based walkthrough of the workflow export named `testng`. This document describes what is represented in the supplied JSON, not a claim that every branch was successfully executed end to end.

## At a glance

The workflow brings together three related capabilities:

1. **Knowledge ingestion from files** stored in a OneDrive folder.
2. **Knowledge ingestion from product website pages** crawled and converted to Markdown.
3. **Conversational retrieval** through an n8n chat interface and webhook endpoint, with vector search, conversation memory, and a web-search tool attached to the agent.

The design goal is to make product knowledge available from both curated documentation and website content, then reuse that knowledge in a chat assistant. The same workflow export contains both ingestion paths and the chat path.

## Architecture

```mermaid
flowchart TD
    subgraph FILES["A. OneDrive documentation ingestion"]
      A[Manual trigger] --> B[Find testing_docs folder]
      B --> C[List folder files]
      C --> D[Filter .md files]
      D --> E[Download file content]
      E --> F[Split on Markdown headings]
      F --> G[Split sections into items]
      G --> H[Enrich section with filename and source]
      H --> I[Recursive Markdown text splitter]
      I --> J[Default data loader + metadata]
      J --> K[Mistral embeddings]
      K --> L[(Pinecone index)]
    end

    subgraph WEB["B. Website ingestion"]
      W1[Firecrawl crawl request] --> W2[Wait]
      W2 --> W3[Fetch crawled page]
      W3 --> W4[Split Markdown into sections]
      W4 --> W5[Split sections into items]
      W5 --> W6[Batch and prepare page content]
      W6 --> W7[Default data loader + URL metadata]
      W7 --> W8[Mistral embeddings]
      W8 --> L
    end

    subgraph CHAT["C. Chat and retrieval"]
      C1[Chat Trigger / Webhook] --> C2[Intent check]
      C2 -->|Greeting branch| C3[Simple greeting response]
      C2 -->|Other input| C4[Prepare chat input + optional page context]
      C4 --> C5[Chat AI Agent]
      C6[Conversation memory] --- C5
      C7[(Pinecone retrieval tool)] --- C5
      C8[Tavily search tool] --- C5
      C9[Mistral / Gemini chat model connections] --- C5
      C5 --> C10[Assistant response]
    end
```

The diagram is a logical summary of the nodes and connections in the export. It does not imply that the workflow was run successfully in the environment represented by the export.

## A. OneDrive Markdown ingestion

The file-ingestion branch is triggered manually and follows this sequence:

| Stage | Nodes / implementation | Purpose |
|---|---|---|
| Discover source | `Get testing_docs Folder`, `Get Files from testing_docs` | Locate the OneDrive folder and enumerate its files |
| Filter | `Filter .md Files` | Keep Markdown files rather than ingesting every file type |
| Download | `HTTP Request` | Fetch file content using the download URL returned by OneDrive |
| Structure | `Split Document Text Into Sections` | Remove YAML front matter, normalize repeated newlines, and split on Markdown headings |
| Fan out | `Prepare Sections For Looping`, `Loop Over Items` | Process individual sections |
| Enrich | `Concatenate Context + Section` | Carry the section text together with filename and source metadata |
| Chunk | `Recursive Text Splitter` | Apply a Markdown-aware recursive splitter with a configured chunk size of 1,200 and overlap of 150 |
| Load and index | `Default Data Loader`, Mistral embeddings, `Pinecone Vector Store File` | Convert content into documents with metadata, embed it, and insert it into Pinecone |

### Why Markdown was used

The workflow explicitly filters for `.md` files and splits content around Markdown headings. This is useful for documentation with meaningful headings, lists, and tables: the ingestion path can preserve more of the document's logical structure than a flat extraction pipeline. The recursive splitter then provides a second chunking stage to keep sections within manageable text windows.

### Metadata carried into the index

The file loader is configured to attach:

- `source`: the source classification from the prepared item.
- `filename`: the originating Markdown filename.

This makes source-aware retrieval and traceability possible, provided the metadata values are populated correctly throughout the upstream nodes.

## B. Website-content ingestion

A separate branch uses Firecrawl to request a crawl of the product documentation site in Markdown format. The export shows a crawl limit of 100 pages, a wait node configured for two minutes, and a subsequent HTTP request that fetches a URL from the preceding item.

The website content is then processed independently:

1. Read the returned page Markdown and source URL.
2. Split the page at level-one to level-three Markdown headings, retaining sections longer than 100 characters (or falling back to the full page when no section survives).
3. Split the sections into individual items and process them in batches of 10.
4. Prepare each item with page content, URL, and source classification.
5. Pass the content through a data loader with URL and content-type metadata.
6. Generate Mistral embeddings and insert the resulting documents into the same Pinecone index used by the file-ingestion path.

The website loader is configured with metadata fields for the source URL and a `type` value of `web`. This provides a way to distinguish website-derived knowledge from OneDrive documents during retrieval and source display.

**Implementation detail to verify:** the export shows a two-minute wait followed by a GET request using a `url` field. It does not show an explicit polling loop that checks a crawl-job status until completion. The exact Firecrawl response shape and whether the wait is sufficient should therefore be verified in a live execution before describing this as a robust asynchronous crawl implementation.

## C. Chat, retrieval, and response flow

The chat path accepts input through both an n8n Chat Trigger and a webhook. The webhook preparation node can append browser page context containing the current page URL, title, and page content.

### Intent routing

The `Check Intent` node is intended to separate simple greetings from other requests. A dedicated Set node returns a short greeting without invoking the full agent. Other messages are passed to the AI Agent.

This is an intentional UX decision: a greeting should receive a natural short response rather than a long documentation-style answer.

**Routing caveat found in the export:** the greeting condition uses a regex operator, while the competitor and RFP conditions appear to use an equality operator with regex-like strings. Also, the IF node's true output is connected to the simple-greeting response. As exported, this does not clearly implement separate greeting, competitor, and RFP routes. Those conditions should be corrected and tested before claiming that specialized competitor/RFP routing works.

### Agent configuration

The `Chat AI Agent` is configured with:

- A detailed system prompt for product-documentation support.
- Query rewriting instructions for follow-up questions that contain ambiguous references.
- A requirement to search the Pinecone knowledge base first for product-specific questions.
- Alternative terminology guidance for related security concepts.
- A web-search tool connection through Tavily, with instructions to prefer official vendor domains.
- A page-context mode for requests originating from the browser extension.
- Structured JSON response instructions for tables, charts, battlecards, and RFP-fit summaries.
- A maximum iteration setting of 20.
- A conversation-memory connection with a 20-message context window.

The export also connects Mistral and Gemini chat-model nodes to the agent. The JSON confirms the model connections, but by itself does not prove the precise runtime fallback behavior or which model was selected for every execution.

### Retrieval configuration

The Pinecone retrieval node is configured in `retrieve-as-tool` mode with `topK: 15`. It is attached to the agent as a tool for searching the documentation knowledge base. Mistral embedding nodes are connected to the Pinecone ingestion and retrieval components.

The agent instructions specify that product-specific answers should be grounded in retrieved results, that source filenames should be cited when available, and that missing product-specific information should not be guessed. Tavily is intended as a secondary source for official website information when the knowledge base does not contain a relevant answer.

## D. Browser page context

The webhook input preparation node checks for a `pageContext` object and, when present, appends:

- Current webpage URL
- Page title
- Page content

The system prompt contains a dedicated instruction for messages marked as a user viewing a webpage. It directs the agent to compare the page's claims or features against the product knowledge base and to avoid calling Tavily in that mode.

This is the workflow-level foundation for the browser-extension experience: the assistant can reason over the page the user is currently viewing alongside the indexed product documentation. The export shows the data path and prompt behavior; it does not independently demonstrate the extension UI or prove that every page can be captured reliably.

## Tools and technologies visible in the export

| Area | Technology / node | Role in this workflow |
|---|---|---|
| Workflow orchestration | n8n | Connects ingestion, routing, tools, and chat |
| Document source | Microsoft OneDrive | Stores Markdown knowledge files |
| Website extraction | Firecrawl | Requests website crawling with Markdown output |
| Document processing | JavaScript Code nodes | Normalize, split, and enrich source content |
| Chunking | Recursive Character Text Splitter | Creates overlapping text chunks |
| Embeddings | Mistral Cloud embeddings | Converts text into vectors |
| Vector database | Pinecone | Stores and retrieves document vectors |
| Chat models | Mistral Cloud and Google Gemini nodes | Language-model connections for the agent |
| Retrieval augmentation | Pinecone Vector Store tool | Supplies relevant indexed context |
| Web search | Tavily | Secondary search tool, instructed to prioritize official domains |
| Conversation context | Window Buffer Memory | Retains recent conversation context |
| Integration endpoint | n8n Webhook | Receives chat and browser-page context |

## Engineering decisions and lessons

- **Separate ingestion paths for files and websites:** each source type has its own extraction and preparation logic, while both feed a shared vector index.
- **Markdown-aware processing:** headings are used as semantic boundaries before recursive chunking.
- **Metadata-first traceability:** filename and URL metadata are attached so retrieved content can be traced to its origin.
- **Conversation-aware queries:** follow-up questions are rewritten using recent chat context before retrieval.
- **Grounded answers over confident guesses:** the prompt prioritizes retrieved documentation for product-specific questions and instructs the assistant not to invent missing specifications.
- **Fast path for greetings:** simple social messages are intended to bypass the full RAG agent.
- **Page-aware assistance:** browser context is passed into the same chat workflow instead of requiring the user to manually restate the page content.

## Review findings and items to validate

These are observations from reading the supplied workflow JSON. They are not claims that the workflow failed in production.

1. **Credential exposure in the export:** the Firecrawl Authorization header contains a literal bearer token. Treat it as compromised: revoke or rotate it, move the replacement into n8n credentials or a secure environment variable, and remove the literal value from every shared export and repository copy. Do not publish this raw JSON.
2. **Intent condition operators:** competitor and RFP patterns look like regular expressions but are configured with equality operators. The true branch also points to the greeting response. Correct the operators and route each intent to the intended handler, then test representative inputs.
3. **Crawl completion handling:** verify the Firecrawl response schema and add status polling/retry handling if the crawl is asynchronous. A fixed wait is not equivalent to checking job completion.
4. **Website loader expression:** the `jsonData` expression in `Default Data Loader Web` appears with a double equals prefix in the supplied export. Validate it in n8n and confirm that the loader receives the intended page-content string.
5. **Website chunk sizing:** the visible website splitter sets an overlap of 100, but the export does not show an explicit chunk-size value for that node. Confirm the effective default or set a deliberate size.
6. **Metadata mapping:** verify that the file loader's `$json.data[0].source` and `$json.data[0].filename` expressions match the actual item shape at that point in the execution.
7. **Shared-index separation:** both file and website content are inserted into the same Pinecone index. Ensure metadata filters and source handling are used where a query needs to distinguish source types.
8. **RFP and competitor behavior:** the prompt describes battlecards and RFP-fit outputs, and a Pinecone retrieval tool is connected. The supplied graph alone does not prove a complete RFP document-upload/analysis/reporting pipeline or validated competitor comparisons.

## Public portfolio and security boundary

This document intentionally describes the product generically. Before publishing any original workflow export or screenshots:

- Remove bearer tokens, API keys, webhook IDs, instance IDs, credential IDs, and private URLs.
- Replace company/product-specific names and private documentation URLs with neutral examples.
- Do not publish the original knowledge-base documents or customer/internal reports.
- Keep a sanitized workflow export only if it has been reviewed node by node.

## Evidence status

| Capability | What the export supports | Portfolio status to use |
|---|---|---|
| OneDrive Markdown ingestion | Nodes and connections are present | Implemented in workflow design; execution evidence should be attached separately |
| Markdown sectioning and chunking | Code and splitter configuration are present | Implemented in workflow design |
| Pinecone indexing with Mistral embeddings | Ingestion and embedding connections are present | Implemented in workflow design |
| Website crawl and indexing | Firecrawl and downstream processing nodes are present | Configured / validate live execution |
| Conversational RAG | Chat trigger, agent, memory, and retrieval tool are connected | Implemented in workflow design |
| Browser page context | Webhook payload preparation and prompt branch are present | Integration path configured |
| Competitor/RFP intent routing | Prompt intent exists, but IF configuration has caveats | Needs correction and validation |
| Production-grade reliability and security | Not established by this export | Not claimed |

## Suggested demo sequence

A concise portfolio walkthrough can show:

1. A Markdown file being discovered in OneDrive and filtered by extension.
2. A section being created with its filename/source metadata.
3. Website Markdown being split and tagged with its source URL.
4. Documents being inserted into Pinecone with Mistral embeddings.
5. A user asking a product question and the assistant retrieving supporting context.
6. A browser page being passed to the webhook and compared with indexed documentation.
7. A deliberately missing specification being handled without inventing an answer.

Use sanitized sample content and redact credentials, private URLs, and proprietary product references in every recording.
