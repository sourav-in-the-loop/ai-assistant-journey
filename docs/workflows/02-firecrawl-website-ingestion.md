# 02 — Published Website Ingestion with Firecrawl

## Objective

Crawl approved public product-documentation pages, convert them to Markdown, split the content into sections and chunks, then index the resulting documents for retrieval.

## Workflow diagram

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
    M["Mistral Cloud Embeddings"] --> L
```

## Node-by-node walkthrough

| Step | Node | Responsibility | Expected hand-off |
|---:|---|---|---|
| 1 | Manual Trigger | Starts the crawl run | Execution begins |
| 2 | HTTP Request (Firecrawl POST) | Submits a crawl job with the approved documentation start URL and crawl options | Crawl/job identifier |
| 3 | Wait | Pauses before polling the crawl result | Delay completed |
| 4 | HTTP Request (crawl results) | Retrieves crawl output after the wait | Page records and Markdown |
| 5 | Split Document Text Into Sections Web | Separates page content into sections | Section records |
| 6 | Prepare Sections For Looping Web | Fans sections into individual items | One section per item |
| 7 | Loop Over Items Web | Processes sections | Current section |
| 8 | Concatenate Context + Section Web | Retains page-level context with section content | Context-enriched section |
| 9 | Done Processing Web | Marks the section-processing branch as complete | Processed collection |
| 10 | Recursive Text Splitter Web | Splits content into embedding-sized chunks | Chunk documents |
| 11 | Default Data Loader Web | Packages text and metadata | Loaded documents |
| 12 | Pinecone Vector Store | Inserts vectors into the shared index | Indexed page chunks |
| 13 | Mistral Cloud Embeddings | Embeds each chunk | Embedding per chunk |

## Crawl configuration recorded in the TDD

| Setting | Reported value |
|---|---|
| Crawl provider | Firecrawl |
| Output format | Markdown |
| Page limit | 100 pages |
| Polling delay | 2 minutes |
| Chunk overlap | 100 characters |
| Chunk size | Not explicitly configured in the described web splitter |
| Markdown split mode | Not explicitly enabled |

## Historical crawl execution evidence

![Website crawl terminal output](../../assets/screenshots/Screenshot%202026-07-11%20122450.png)

The captured local run reports 162 pages crawled with zero reported errors and 1,876 chunks ingested. These are run-specific terminal figures. They do not prove complete documentation coverage, content quality, deduplication, or current scheduled-crawl health.

## Why the configuration mismatch matters

The OneDrive path has an explicit 1,200-character chunk size and 150-character overlap. The website path has a 100-character overlap but no explicit chunk size in the supplied node configuration. Relying on a library default makes behaviour version-dependent and makes retrieval comparisons harder.

**Recommended change:** Set an explicit chunk size and document the splitter version and separator order. Evaluate website and OneDrive chunks with the same retrieval test set before changing production defaults.

## Metadata contract

For every crawled page, preserve:

- Canonical page URL.
- Page title.
- Crawl timestamp.
- Source type, such as `public_documentation`.
- Section heading.
- Chunk index and content hash.
- Crawl job identifier (internal only; do not expose private job IDs publicly).

This is a recommended contract. Verify actual metadata fields against the deployed workflow before claiming they are all implemented.

## Reliability and quality risks

| Risk | Consequence | Recommended control |
|---|---|---|
| Fixed two-minute wait is too short | Crawl may still be running; result set may be incomplete | Poll job status until terminal state with timeout and bounded backoff |
| Crawl exceeds page limit | Documentation coverage is incomplete | Record coverage and paginate/partition crawl if allowed |
| Navigation, footer or duplicate pages are indexed | Retrieval noise | Canonicalize URLs, deduplicate by content hash and filter boilerplate |
| Website tables are flattened | Requirements or product limits lose structure | Preserve table headers and test extraction quality |
| Chunk size uses implicit default | Inconsistent chunking | Configure explicit size and splitter version |
| Page content contains prompt injection | Retrieved text may attempt to manipulate the model | Treat crawled text as untrusted evidence, never instructions |
| Provider returns partial/error payload | Invalid content can enter the vector store | Validate status, schema, page count and non-empty Markdown |

## Validation plan

1. Crawl a small, stable documentation section and record expected URLs.
2. Confirm the crawl reaches a terminal state before parsing.
3. Compare returned page count with the crawl result metadata.
4. Inspect a page containing tables, nested headings and code snippets.
5. Confirm canonical URLs survive through chunk metadata and retrieval.
6. Run the same query against website and OneDrive sources and inspect source attribution.
7. Re-run the crawl without content changes and confirm deduplication or stable upsert behaviour.

## Security and publication boundary

The original design included a Firecrawl bearer credential in workflow configuration. Do not publish it or reproduce its header. If a credential was ever committed or shared outside a trusted secret store, rotate/revoke it and review usage. Public documentation should show only a placeholder such as `FIRECRAWL_API_KEY` and should not include private crawl endpoints or customer-specific pages.

## Re-crawl and replacement pattern to adopt

Treat each canonical page URL as a source record. Compute a content hash after normalizing extracted Markdown; skip unchanged pages and refresh only changed pages. Preserve URL, page title, section, crawl timestamp and content hash on every chunk. Use deterministic chunk IDs or a source-version strategy so old page content does not remain searchable after a documentation update.

The external Notion/Supabase example demonstrates deleting a prior source's vectors by metadata ID before re-embedding. Its storage-specific operations must not be copied directly into Pinecone. Prefer a staged new-version write and verified activation where feasible.

Also replace the fixed two-minute assumption with bounded status polling: continue while the crawl is pending, stop on a terminal state, and fail safely after a maximum elapsed time. See [n8n template pattern research](../n8n-template-pattern-research.md#1-make-document-ingestion-idempotent).
