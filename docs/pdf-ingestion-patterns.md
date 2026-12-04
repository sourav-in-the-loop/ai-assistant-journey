# PDF Ingestion and Background Processing Patterns

> This document records PDF-RAG and asynchronous-ingestion patterns explored during the project's development. It intentionally describes the engineering ideas and tool categories without naming the external learning repository used as a reference. It distinguishes reference patterns from the implementation visible in the project's own backend snapshots.

## 1. Why separate upload from ingestion?

PDF parsing, chunking, embedding generation, and vector-store writes can take longer than a normal HTTP request. Processing the entire document synchronously inside an upload endpoint can make the request slow, increase timeout risk, and make retries difficult.

A more scalable pattern is:

1. Accept the PDF upload.
2. Save the file to a controlled upload location.
3. Create a background job containing the file path and metadata.
4. Return an upload acknowledgement to the client.
5. Let a worker process the file independently.
6. Extract text, split it into chunks, generate embeddings, and write vectors to the vector database.
7. Track job status and surface failures so the user can distinguish "uploaded" from "ready to query".

This separates the user-facing upload experience from the heavier ingestion workload.

## 2. Reference architecture patterns studied

The learning example demonstrates the following tool roles:

| Concern | Tool / approach | Role |
|---|---|---|
| Upload API | Express | Receives the PDF upload request. |
| Multipart file handling | Multer | Saves the uploaded file and supplies its path and metadata. |
| Background job queue | BullMQ | Enqueues a file-processing job rather than doing all work in the upload request. |
| Queue broker | Valkey (Redis-compatible) | Provides the connection used by the job queue. |
| Background execution | Worker process | Consumes queued jobs and performs document processing separately from the API. |
| PDF extraction | LangChain PDFLoader | Loads PDF pages as document objects. |
| Embeddings | OpenAI embedding integration | Converts document content into vectors. |
| Vector storage | Qdrant | Stores and retrieves embedded document content. |
| Local orchestration | Docker Compose | Starts the queue broker and vector database as supporting services. |

The example also includes a Next.js client and authentication-related dependencies. Those are UI/application concerns rather than core RAG ingestion steps.

### Important implementation-reading note

The reviewed worker imports a text-splitting class and contains a comment describing a chunking step, but the visible execution path loads the PDF and passes the resulting documents directly to the vector store. Therefore, the reference code should not be cited as proof of a fully implemented chunking stage. In a production ingestion pipeline, explicitly split the extracted content before embedding and verify chunk boundaries, metadata, and page references.

## 3. How this relates to the assistant project

The project's own backend snapshots use a different primary stack:

| Layer | Project backend snapshot |
|---|---|
| API | FastAPI |
| PDF / office-document extraction | Python RFP parsing and document-loading utilities |
| Chunking | Markdown-aware / structure-aware chunking, with table-preservation considerations |
| Embeddings | Mistral embedding model in the reviewed backend snapshot |
| Vector database | Pinecone, with an in-memory development fallback |
| Keyword retrieval | BM25 |
| Hybrid ranking | Reciprocal Rank Fusion (RRF) |
| Orchestration | n8n workflows alongside the Python API |

The background-queue pattern is an architectural option for handling larger or slower ingestion workloads. It should be labelled **explored / considered** unless a queue-backed worker is confirmed in the target project snapshot. Do not imply that BullMQ, Valkey, or Qdrant are part of the current FastAPI backend merely because they appear in the learning example.

## 4. Practical workarounds and engineering lessons

### A. Avoid long-running upload requests

**Problem:** A large PDF can take too long to parse and embed inside a single HTTP request.

**Pattern:** Store the file, enqueue a job, and let a separate worker handle ingestion.

**Additional implementation detail:** Return a job/document identifier and expose a status endpoint such as queued, processing, indexed, or failed. Acknowledge upload success separately from indexing completion.

### B. Make ingestion retryable

**Problem:** An embedding provider or vector database can fail after the file has been uploaded.

**Pattern:** Keep ingestion jobs independent and retry transient failures with bounded backoff. Make vector upserts idempotent so a retry does not create duplicate chunks.

**Additional implementation detail:** Use stable document and chunk IDs derived from the source identity and chunk position/content hash.

### C. Preserve source metadata

**Problem:** Extracted text without source context is difficult to cite or debug.

**Pattern:** Attach metadata such as filename, page number, section heading, source type, and document identifier to each chunk. Return the metadata with retrieval results so answers can point back to evidence.

### D. Keep chunking explicit

**Problem:** Embedding a whole PDF page or document as one unit can reduce retrieval precision; arbitrary splitting can break tables and technical requirements.

**Pattern:** Extract first, then split using document structure where possible. Preserve page boundaries, headings, table rows, and overlap intentionally. Validate chunk size against the embedding model's limits.

### E. Separate operational state from vector content

**Problem:** A vector store alone does not provide a complete ingestion lifecycle.

**Pattern:** Track upload metadata and processing status separately from embedded chunks. This makes it possible to show progress, retry failed jobs, and avoid telling users a document is searchable before indexing has finished.

## 5. What to demonstrate in a portfolio

A useful demo can show the lifecycle rather than only a final chat answer:

1. Upload a sample PDF.
2. Show the upload acknowledgement and document/job ID.
3. Show the processing state.
4. Show extracted text or representative chunks with page/section metadata.
5. Show that chunks are indexed.
6. Ask a question grounded in the uploaded PDF.
7. Show the answer and the supporting source/page.
8. Demonstrate a failure or retry path if one is available.

Use fictional or public sample PDFs only. Do not publish internal product documents, customer data, API keys, or private infrastructure details.

## 6. Portfolio status and evidence boundaries

- **Studied / explored:** queue-based ingestion, background workers, PDF loading, embedding, vector storage, and containerized supporting services.
- **Present in the reviewed project backend:** FastAPI-based document/RFP parsing, chunking and retrieval components, Mistral embeddings, Pinecone integration, and in-memory fallback.
- **Requires separate verification:** whether a queue-backed ingestion worker was integrated into the target project, and whether upload/job status is exposed end to end.
- **Not claimed:** production deployment, guaranteed retry semantics, durable job tracking, or use of the reference example's exact stack in the project's backend.

The purpose of this page is to show the engineering approaches considered and the trade-offs understood, without presenting a learning reference as original project code.
