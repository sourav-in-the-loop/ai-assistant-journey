# n8n Pattern Research — Applying Reusable Workflow Techniques

## Why this document exists

The project uses a custom n8n design rather than importing a public template wholesale. To improve reliability and maintainability, selected patterns were studied from [enescingoz/awesome-n8n-templates](https://github.com/enescingoz/awesome-n8n-templates), then mapped to the needs and known gaps of this assistant.

The reference repository is a curated collection of community workflows, not a guarantee that every template is secure, current, or production-ready. The patterns below are engineering references to validate—not drop-in production approvals.

## Pattern-to-project mapping

| Pattern found in the reference collection | Technique observed in the workflow | Where it helps this project | Adoption decision |
|---|---|---|---|
| [Upsert huge documents in a vector store with Supabase and Notion](https://github.com/enescingoz/awesome-n8n-templates/blob/main/Notion/Upsert%20huge%20documents%20in%20a%20vector%20store%20with%20Supabase%20and%20Notion.json) | Identify a source record, remove its previous vectors by metadata ID, then re-fetch, split and re-embed the latest content | OneDrive and website re-ingestion | Adopt the source-version replacement pattern, but use Pinecone-compatible delete/upsert operations and stable IDs |
| [Chat with PDF docs using AI (quoting sources)](https://github.com/enescingoz/awesome-n8n-templates/blob/main/PDF_and_Document_Processing/Chat%20with%20PDF%20docs%20using%20AI%20(quoting%20sources).json) | Preserve file metadata, retrieve a bounded number of chunks, ask for chunk references, and validate answer/citation shape with a Structured Output Parser | Product Q&A and RFP evidence traceability | Adopt source-aware retrieval and schema validation; citations must be checked against retrieved chunk IDs in code |
| [Personal Shopper Chatbot with RAG](https://github.com/enescingoz/awesome-n8n-templates/blob/main/OpenAI_and_LLMs/Personal%20Shopper%20Chatbot%20for%20WooCommerce%20with%20RAG%20using%20Google%20Drive%20and%20openAI.json) | Normalize `sessionId` into a dedicated field before attaching Window Buffer Memory; separate agent tools from vector-store retrieval | Chat memory and input normalization | Adopt strict session validation and one canonical session field; never fall back to a shared session |
| [Resilient REST API Sync with Retries, Validation, and Sanitized Errors](https://github.com/enescingoz/awesome-n8n-templates/blob/main/Other_Integrations_and_Use_Cases/Resilient%20REST%20API%20Sync%20with%20Retries,%20Validation,%20and%20Sanitized%20Errors.json) | HTTP timeout, bounded retry, explicit error output, required-field validation, and sanitized failure records | Firecrawl, OCR, model, Pinecone and other external API calls | Adopt bounded retries for transient failures, validation before downstream nodes, and a safe failure branch |
| [Signed Webhook HMAC Guard with Timestamp Window](https://github.com/enescingoz/awesome-n8n-templates/blob/main/Other_Integrations_and_Use_Cases/Signed%20Webhook%20HMAC%20Guard%20with%20Timestamp%20Window.json) | Verify HMAC-SHA256 over exact raw request bytes, enforce timestamp freshness, validate event ID and content type, then branch before business logic | Chat, RFP and feedback webhook protection | Adopt only when the calling client can sign requests; otherwise use gateway/API-key/OAuth authentication. Add persistent event-ID deduplication |
| [Generate content with AI agents through a QA gate and human approval](https://github.com/enescingoz/awesome-n8n-templates/blob/main/OpenAI_and_LLMs/Generate%20content%20with%20AI%20agents%20through%20a%20QA%20gate%20and%20human%20approval%20before%20publishing.json) | Model generates; deterministic Code node checks required sections, source links and prohibited claims; passing output goes to human approval | RFP analysis and promotion of feedback-derived knowledge | Adopt deterministic QA and reviewer approval before consequential outputs or KB promotion |

## 1. Make document ingestion idempotent

### Problem in the current design snapshot

The supplied TDD describes vector insertion into Pinecone but does not describe a stable document-version replacement strategy. Re-running ingestion may therefore leave old chunks alongside new chunks unless IDs/deletes are handled elsewhere.

### Recommended pattern

1. Compute a stable `source_id` from the canonical URL or managed file ID.
2. Compute a `content_hash` from normalized source content.
3. If the hash is unchanged, skip re-embedding.
4. If content changed, delete vectors for that `source_id` (or a specific version) before writing the replacement set.
5. Assign deterministic vector IDs such as `source_id:chunk_index:content_hash_prefix`.
6. Store provenance metadata on every chunk: `source_id`, `source_type`, `source_url`, `title`, `section`, `chunk_index`, `content_hash`, `ingested_at`, `review_status`.
7. Record an ingestion manifest with counts for discovered, unchanged, inserted, deleted and failed chunks.

**Important:** Delete-then-insert is not automatically atomic. A failed run between deletion and insertion can temporarily remove a document from retrieval. For safer replacement, write a new version first, verify the new chunk count, switch an active-version marker/filter, then retire the old version where the vector-store design supports it.

### Fit to this project

Apply the same source lifecycle to both OneDrive Markdown and Firecrawl pages. Keep source types distinguishable and do not mix feedback records into authoritative product-document retrieval.

## 2. Make answers traceable to retrieved evidence

### Pattern observed

The PDF Q&A example carries file metadata into the vector store, limits the number of retrieved chunks, asks the model to identify used chunk references, and uses a Structured Output Parser for a predictable answer/citation object.

### Recommended response contract

```json
{
  "answer": "Concise answer grounded in the retrieved evidence.",
  "citations": [
    {
      "chunk_id": "source-123:chunk-04",
      "source_title": "Endpoint policy guide",
      "source_url": "https://docs.example.test/policy",
      "section": "Policy configuration"
    }
  ],
  "insufficient_evidence": false
}
```

This is a proposed contract, not an existing response from the source TDD. A deterministic validation step must verify that each cited `chunk_id` exists in the retrieval result for that request. Do not let the model invent URLs, filenames, page numbers or chunk IDs. If no retrieved chunk supports the claim, return an evidence gap rather than a fabricated citation.

Also evaluate retrieval quality before simply increasing topK. More chunks can add noise and consume context. Test query rewriting, metadata filters, hybrid retrieval and reranking against a fixed question set.

## 3. Harden session memory

Normalize the incoming session ID once, validate its format and pass that exact field into memory. If missing, either reject the request or mint a cryptographically random ID at a trusted server boundary and return it to the client. Never use `default-session`.

Add tests for:
- Two users chatting concurrently.
- Two tabs with independent conversations.
- A follow-up within one session.
- A missing, malformed or expired session ID.

## 4. Add bounded retries and explicit failure paths

The reliability example demonstrates a practical baseline: request timeout, finite retry count, a delay between attempts, an error output, and a sanitized failure record.

Recommended policy by operation:

| Operation | Retry guidance |
|---|---|
| Firecrawl status/result polling | Bounded polling until a terminal state; stop at a maximum elapsed time |
| Transient HTTP 429/5xx | Retry with exponential backoff and jitter; respect Retry-After |
| Invalid request / 4xx validation error | Do not blindly retry |
| Embedding or vector insert | Retry only with stable IDs/idempotent upsert semantics |
| LLM generation | Retry transient provider errors carefully; avoid duplicate billable calls where possible |
| OCR upload | Retry only when the request is safe to replay and the file/job ID is stable |

Every failure branch should emit a correlation ID, operation name, sanitized error category, retryable flag and timestamp. Do not store authorization headers, raw API keys, full customer RFP text or unrestricted provider error payloads in general logs.

Configure a workflow-level Error Trigger workflow for unexpected node failures in addition to local error branches.

## 5. Authenticate webhooks before business logic

The HMAC example verifies the exact raw body, signature format, timestamp freshness, event ID and JSON content type before routing to business nodes. It also notes that timestamp freshness alone does not prevent duplicate deliveries.

For this project:
- Prefer an API gateway or a supported n8n authentication mode where appropriate.
- Use HMAC only if the extension/backend can securely hold and rotate a shared signing secret. A browser extension is a public client; embedding a long-lived HMAC secret in its package does not protect it.
- For browser-extension traffic, consider a short-lived token issued by an authenticated backend, origin controls as a supplementary measure, rate limiting, payload limits and server-side authorization.
- For server-to-server RFP/feedback calls, use signed requests or OAuth/API credentials held server-side.
- Persist processed event IDs to make webhook handling idempotent.
- Return generic authentication failures and avoid revealing whether a signature, timestamp or event ID check failed.

## 6. Add a deterministic QA gate and human approval

Use the model for interpretation, not final authority. A Code node can check structural requirements before a result is shown or promoted.

For RFP analysis, the QA gate should verify:
- Every requirement has a stable ID.
- Every Present/Partial/Absent/Unclear classification has a rationale.
- Evidence references resolve to extracted RFP text or approved product-document chunks.
- Unsupported claims are flagged.
- Required risk categories are present or explicitly marked not found.
- Output matches a JSON schema.

A reviewer should approve high-impact interpretations and any new knowledge item before it enters the authoritative vector index. A user thumbs-up alone is not an approval.

## 7. Practical implementation order

| Priority | Change | Why first |
|---|---|---|
| P0 | Remove shared default session; protect webhook entry points; rotate exposed credentials | Prevent cross-session leakage and unauthorized access |
| P1 | Stable source IDs, content hashes, versioned upsert and provenance metadata | Prevent stale/duplicate chunks and make answers auditable |
| P1 | Explicit chunk size for website ingestion; table-preservation tests | Reduce unpredictable retrieval quality |
| P1 | Bounded retries, timeouts, sanitized error branches and Error Trigger workflow | Prevent silent partial failures |
| P2 | Structured answer schema with server-validated citations | Make answers verifiable |
| P2 | Deterministic RFP QA gate and human review | Reduce unsupported compliance/sales conclusions |
| P2 | Isolate feedback vectors and require reviewer approval for KB promotion | Prevent feedback from becoming false ground truth |

## Source and attribution

This research references workflow JSONs from [enescingoz/awesome-n8n-templates](https://github.com/enescingoz/awesome-n8n-templates), a community collection whose README identifies the repository license as **CC BY 4.0**. The project-specific recommendations and mappings here are original analysis; the linked template files remain the work of their respective contributors. Review each source workflow's own notes, credentials, node versions and license/attribution requirements before reuse. No raw template JSON, credentials or private configuration has been copied into this project.

## Evidence boundary

The source workflows are examples, not proof that these patterns have been implemented in this assistant. The recommendations above are proposed engineering improvements. Mark each item implemented only after changing the actual workflow and testing it.
