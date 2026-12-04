# 01 — OneDrive Markdown Ingestion

## Objective

Bring approved supplementary product documentation from managed OneDrive storage into the assistant's retrieval index. The source TDD describes Markdown files as the ingestion format, with a manual trigger and a two-stage structure/chunking process.

## Workflow diagram

```mermaid
flowchart TD
    A["Manual Trigger"] --> B["Get testing_docs Folder"]
    B --> C["Get Files from testing_docs"]
    C --> D["Filter .md Files"]
    D --> E["HTTP Request · fetch raw file"]
    E --> F["Split Document Text Into Sections"]
    F --> G["Prepare Sections For Looping · splitOut"]
    G --> H["Loop Over Items · splitInBatches"]
    H --> I["Concatenate Context + Section"]
    I --> H
    H --> J["Recursive Text Splitter"]
    J --> K["Default Data Loader"]
    K --> L["Pinecone Vector Store · insert"]
    M["Mistral Cloud Embeddings"] --> L
```

## Node-by-node walkthrough

| Step | Node | Responsibility | Expected hand-off |
|---:|---|---|---|
| 1 | Manual Trigger | Starts the ingestion run from the editor | Execution begins |
| 2 | Get testing_docs Folder | Resolves the configured OneDrive folder | Folder identifier |
| 3 | Get Files from testing_docs | Lists files in that folder | File metadata |
| 4 | Filter .md Files | Restricts processing to Markdown files | Eligible file list |
| 5 | HTTP Request | Fetches raw file content | File text |
| 6 | Split Document Text Into Sections | Code node separates content around Markdown headings and attaches file context | Section objects |
| 7 | Prepare Sections For Looping | Uses splitOut to fan sections into individual items | One section per item |
| 8 | Loop Over Items | Processes section items in batches | Current section |
| 9 | Concatenate Context + Section | Code node combines parent/document context with the current section | Context-enriched text |
| 10 | Recursive Text Splitter | Splits long sections into bounded chunks | Chunk documents |
| 11 | Default Data Loader | Converts text and metadata into document objects for the vector node | Loaded documents |
| 12 | Pinecone Vector Store | Inserts vectors into the shared index | Indexed chunks |
| 13 | Mistral Cloud Embeddings | Converts each chunk into an embedding vector | Embedding per chunk |

The exact wiring of embedding and vector-store nodes is represented conceptually above; consult the sanitized technical design for the source snapshot's integration notes.

## Historical execution evidence

![Supplementary Markdown ingestion terminal output](../../assets/screenshots/Screenshot%202026-07-11%20114153.png)

This local terminal capture reports 528 section-chunks loaded, 554 supplementary chunks ingested and 178 tables preserved in that particular run. Treat these as historical run output—not a benchmark, a guarantee of current index contents, or proof that every table was semantically preserved correctly.

## Chunking configuration recorded in the TDD

| Parameter | Value |
|---|---:|
| Chunking component | Recursive Text Splitter |
| Chunk size | 1,200 characters |
| Chunk overlap | 150 characters |
| Split mode | Markdown-aware |

The upstream Code node performs structural segmentation before recursive splitting. That distinction matters: heading-based sections preserve topic boundaries, while the recursive splitter enforces chunk-size limits.

## Data contract to preserve

Each indexed chunk should retain enough metadata to identify its source and location. The supplied design establishes a filename/source context, but a robust production contract should also carry:

- `source_type`: `onedrive_markdown`
- `source_file`: sanitized filename or stable document key
- `section_heading`: nearest Markdown heading
- `chunk_index`: stable position within the source
- `ingested_at`: ingestion timestamp
- `content_hash`: hash used to detect unchanged content

The list above is a recommended metadata contract, not a claim that every field was present in the original node configuration.

## Failure modes and controls

| Failure mode | Why it matters | Recommended control |
|---|---|---|
| Folder lookup returns no result | Ingestion silently has nothing to process | Validate folder resolution and emit a clear run summary |
| Non-Markdown or empty file reaches the parser | Wasted work or malformed chunks | Validate extension, MIME type and non-empty content |
| Download request fails or returns HTML/error text | Error payload may be embedded as product knowledge | Check HTTP status and content before parsing |
| Heading split breaks a table | Rows may lose column context | Keep table headers with rows; test long and multi-page tables |
| Re-run inserts duplicates | Retrieval can return repeated copies | Stable chunk IDs and content-hash-based upsert |
| Embedding/API rate limit | Partial ingestion | Bounded retry with backoff and per-file error tracking |
| One file fails mid-run | Other files may remain unprocessed | Isolate failures per file and produce a retryable failure report |

## Validation plan

1. Ingest a short Markdown page with multiple heading levels.
2. Ingest a page containing a Markdown table and a long table that crosses the chunk boundary.
3. Ingest an empty file and a file with only front matter; verify they are skipped or rejected.
4. Re-run an unchanged file; verify that duplicate chunks are not created.
5. Change one paragraph; verify only the intended document/chunks are refreshed if incremental indexing is implemented.
6. Retrieve by a distinctive product term and verify the returned chunk retains filename and section provenance.

## Known limitation in the source snapshot

The TDD describes a **Manual Trigger** and explicitly says automatic OneDrive change detection was not implemented in that snapshot. Scheduled or event-driven ingestion should be described as a future enhancement unless independently verified.

## Security boundary

Never publish OneDrive folder IDs, tenant identifiers, OAuth tokens, private document names, or internal product documents. Use synthetic Markdown fixtures in public demonstrations.

## Re-ingestion pattern to adopt

A useful pattern in the external template collection is source-version replacement: identify all chunks belonging to a document by a stable metadata ID, then refresh that document's indexed representation rather than blindly appending another copy.

For this workflow, use a stable OneDrive file ID as `source_id`, plus a normalized-content hash. Skip unchanged files. For changed files, write a new version with deterministic chunk IDs, verify the new chunk count, then retire the previous version. A simple delete-before-insert sequence is easier to build but can leave a document temporarily absent if insertion fails; versioned activation is safer where the index design supports it.

The reference example uses Supabase, not Pinecone, so its exact delete node and query syntax are not portable. Reuse the lifecycle idea, not the provider-specific implementation. See [n8n template pattern research](../n8n-template-pattern-research.md#1-make-document-ingestion-idempotent).
