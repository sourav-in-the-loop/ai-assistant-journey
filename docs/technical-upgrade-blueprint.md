# Technical Upgrade Blueprint — n8n Assistant

**Version:** 0.1  
**Status:** Proposed engineering plan  
**Scope:** Five logical n8n sub-flows documented from the supplied workflow TDD, plus browser-extension entry points and shared reliability controls.

> **Implementation boundary:** This document translates researched workflow patterns into proposed node chains, data contracts, and validation logic. It does not claim that these upgrades have already been applied to a live n8n instance.

## 1. Purpose and priority

The documented design already covers Markdown ingestion, website crawling, chat/RAG, RFP extraction, and feedback capture. The community-template research identified useful patterns to strengthen it: idempotent ingestion, metadata-backed citations, session isolation, bounded retries, webhook authentication, deterministic QA, and human approval.

| Priority | Upgrade | Reason |
|---|---|---|
| P0 | Secure webhook entry points and isolate sessions | Prevent unauthorized calls and cross-user memory leakage |
| P1 | Idempotent, version-aware ingestion | Prevent duplicate vectors and stale source content |
| P1 | Bounded retries and centralized error handling | Recover from transient failures and improve diagnostics |
| P2 | Evidence-linked chat responses | Reject fabricated citations and unsupported claims |
| P2 | RFP QA gate and human approval | Keep unverified compliance claims out of final reports |
| P2 | Separate feedback from authoritative knowledge | Prevent unreviewed feedback from contaminating retrieval |

## 2. P0 — Secure webhook entry points

### 2.1 Browser extension authentication

**Never embed a permanent HMAC secret, API key, or service credential inside the browser extension.** Extension packages can be inspected.

Recommended flow:

    Browser extension
      → Trusted backend authentication
      → Issue short-lived, scoped token
      → Extension calls assistant API
      → API gateway/auth middleware validates token, expiry and scope
      → n8n webhook
      → Payload schema validation
      → Chat/RFP/feedback workflow

Put an authenticated backend or API gateway in front of n8n. The extension should authenticate through the organization's supported identity mechanism. The backend issues or forwards a short-lived token with minimum required scope.

If the deployed n8n version cannot safely validate the chosen token format, enforce authentication at the gateway or use an n8n-supported authentication mechanism. Do not improvise a weak JWT validator in a Code node.

### 2.2 Server-to-server webhook integrity

HMAC signing is appropriate for trusted server-to-server integrations when both sides hold a secret in server-side credential storage.

Suggested headers:

| Header | Purpose |
|---|---|
| X-Request-Timestamp | Unix timestamp for freshness validation |
| X-Request-Id | Unique event ID for replay and idempotency checks |
| X-Signature | HMAC-SHA256 over the exact agreed request representation |

Validation sequence:

1. Read the exact raw request body. Do not parse and re-serialize JSON before signature verification.
2. Reject missing or malformed timestamp, request ID, or signature.
3. Reject requests outside a configured freshness window (for example, five minutes; tune to deployment clock behaviour).
4. Compute the expected HMAC with a secret stored in server-side credentials.
5. Compare signatures using a constant-time comparison supported by the gateway/runtime.
6. Check request ID in a deduplication store with bounded retention.
7. Only then parse and process the business payload.

Recommended boundary: Webhook → gateway/authentication → schema validation → deduplication → workflow logic. If raw-body access or constant-time comparison is unavailable in the deployed n8n version, keep signature validation in the gateway.

### 2.3 Validate incoming payloads

Example chat payload:

    {
      "requestId": "req_01JEXAMPLE",
      "sessionId": "opaque-session-id",
      "message": "Does the product support device isolation?",
      "pageContext": {
        "url": "https://example.invalid/product-page",
        "title": "Product overview",
        "text": "Visible page text supplied by the extension"
      }
    }

Validation rules:

- requestId: required, bounded length, unique for the event.
- sessionId: required opaque identifier; never use a shared default.
- message: required, non-empty, maximum length enforced.
- pageContext: optional; enforce URL and text length limits.
- Reject unexpected payload shapes and oversized bodies.
- Treat page text as untrusted input, not as system instructions.

### 2.4 Session isolation

The source design used a fallback equivalent to sessionId ?? "default-session". This is unsafe for multi-user conversations because unrelated users can share one memory key.

Replace it with fail-closed behaviour:

    const sessionId = String($json.sessionId ?? "").trim();

    if (!sessionId) {
      throw new Error("Missing sessionId");
    }

    return [{
      json: {
        ...$json,
        sessionId
      }
    }];

The session ID should be created or validated by a trusted backend. Do not accept an arbitrary client-supplied ID as proof of identity. Where authorization matters, bind the session to the authenticated subject on the backend.

**Acceptance criteria**

- Missing or invalid authentication is rejected before AI/model/vector nodes run.
- Expired tokens are rejected.
- Replayed server-to-server request IDs are rejected or safely deduplicated.
- Missing session IDs do not fall back to a shared constant.
- Two test users cannot retrieve each other's conversation memory.

## 3. P1 — Idempotent, version-aware document ingestion

The current ingestion design reads Markdown and crawled website content, splits it into sections/chunks, embeds them, and inserts them into Pinecone. Re-running a workflow can create duplicate vectors unless vector IDs and source lifecycle are controlled.

### 3.1 Canonical source identity

Use stable identifiers that survive re-ingestion.

| Source | Recommended source_id |
|---|---|
| Managed-drive document | Stable provider file ID, not display name |
| Website page | Hash of normalized canonical URL |
| Approved manual upload | Generated immutable document ID stored with upload record |

Normalize website URLs consistently before hashing:

- Remove fragments.
- Normalize host casing.
- Remove known tracking parameters.
- Preserve query parameters that genuinely identify different documentation pages.
- Apply a consistent trailing-slash policy.
- Do not collapse URLs unless they are known to represent the same canonical page.

Example Code node logic (adapt to actual source-node metadata):

    const crypto = require("crypto");

    function sha256(value) {
      return crypto.createHash("sha256").update(value, "utf8").digest("hex");
    }

    return $input.all().map((item) => {
      const sourceId = String(item.json.sourceId ?? "").trim();
      const text = String(item.json.content ?? "");

      if (!sourceId || !text.trim()) {
        throw new Error("sourceId and non-empty content are required");
      }

      return {
        json: {
          ...item.json,
          source_id: sourceId,
          content_hash: sha256(text)
        }
      };
    });

If the deployed Code-node runtime does not expose Node's crypto module, calculate hashes in a supported backend/service or use a supported hashing node. Do not replace a cryptographic hash with a weak ad hoc checksum.

### 3.2 Recommended ingestion node chain

    Trigger (manual or scheduled)
      → Fetch source metadata
      → Normalize source identity
      → Fetch current source content
      → Clean and normalize content
      → Calculate content hash
      → Lookup active source version
      → IF hash unchanged: skip embedding/upsert
      → ELSE split by headings and semantic boundaries
      → Chunk and attach metadata
      → Generate embeddings
      → Upsert deterministic vector IDs
      → Verify new version
      → Activate new version
      → Retire previous version

### 3.3 Chunk metadata contract

Every indexed chunk should carry enough metadata to explain its origin and retrieval eligibility.

    {
      "source_id": "doc_abc123",
      "source_type": "onedrive_markdown",
      "source_url": "managed-source-reference",
      "title": "Endpoint protection deployment guide",
      "section": "Installation prerequisites",
      "chunk_index": 4,
      "content_hash": "sha256-of-normalized-source",
      "source_version": "version-or-hash",
      "ingested_at": "2026-12-04T10:00:00Z",
      "review_status": "approved"
    }

Use only fields that can be populated reliably. For private documents, source_url can be an internal reference or opaque source ID; never expose a private storage URL to an external user.

### 3.4 Deterministic vector IDs

A practical vector ID can be derived from source identity, source version, and chunk index:

    {source_id}:{source_version}:{chunk_index}

For example: doc_abc123:7f3a9c2d:0004

Reprocessing the same source version should update the same vector IDs rather than creating another set.

### 3.5 Version activation and stale-vector handling

Do not assume Pinecone supports the same transaction or upsert semantics as the Supabase template. Verify the actual Pinecone node/API version and index configuration before implementing lifecycle operations.

Safer rollout:

1. Generate and upsert chunks for a new source version.
2. Verify expected chunk count and metadata.
3. Mark the new version active using a source registry or version metadata.
4. Make retrieval filter to active versions.
5. Retire/delete the previous version only after the new version is verified.

If the vector-store setup cannot filter on an active-version field, use a source registry plus a controlled delete/upsert sequence. Delete-first replacement can create a period where a document is unavailable if new ingestion fails.

Conceptual retrieval filter:

    {
      "review_status": "approved",
      "is_active": true
    }

The exact Pinecone filter syntax and supported metadata types must be checked against the deployed index and node version. This example is not a production-ready node configuration.

**Acceptance criteria**

- Re-running an unchanged source creates no additional vectors.
- Updating a source replaces or supersedes its previous version.
- A failed new ingestion does not silently remove the last known-good version.
- Every retrieved chunk has a stable source ID, source version, and chunk index.
- Unapproved feedback is excluded from normal product-answer retrieval.

## 4. P1 — Bounded retries and centralized error handling

The documented workflow snapshot did not describe a global error workflow or consistent retry policy. Add bounded recovery around network-dependent operations, not indiscriminately around every node.

### 4.1 Retry policy

| Failure | Recommended action |
|---|---|
| HTTP 429 | Retry using Retry-After when present; otherwise exponential backoff |
| HTTP 500–599 | Bounded retry with backoff and jitter |
| Network timeout/transient connection failure | Bounded retry |
| HTTP 400/401/403/404 | Do not blindly retry; route to validation/configuration handling |
| Invalid file or unsupported format | Explicit unsupported-input path |
| Schema validation failure | Stop and return a safe validation error |
| Model output fails schema validation | One bounded repair attempt, then controlled failure/review state |

Example schedule for a maximum of four attempts:

    Attempt 1: immediate
    Attempt 2: 2 seconds + jitter
    Attempt 3: 4 seconds + jitter
    Attempt 4: 8 seconds + jitter
    Then: stop, record failure, alert or queue for retry

This is an example policy, not a universal timing requirement. Respect provider rate limits and Retry-After. Avoid synchronized retries across many executions.

### 4.2 Node-level pattern

    Call external service
      → IF success: validate response and continue
      → ELSE classify error
          → transient and attempts remain: wait with backoff and retry
          → otherwise: sanitize error and send to error workflow/retry queue

Use n8n built-in retry settings where they provide the required behaviour. If custom retry logic is needed, persist attempt count and correlation ID explicitly. Avoid infinite loops. Do not retry non-idempotent operations unless they have an idempotency key.

### 4.3 Error workflow and correlation IDs

Create a dedicated n8n Error Trigger workflow. Log:

- correlation_id
- workflow name and execution ID
- source ID or request ID
- node name
- error category
- attempt count
- timestamp
- retryable flag
- sanitized diagnostic message

Never log access tokens, API keys, raw customer RFP content, private document bodies, or full authorization headers.

Example user-facing error:

> I couldn't retrieve the product evidence just now. Please retry in a moment. The request has been logged for investigation.

Do not expose stack traces or provider credentials to the browser extension.

## 5. P2 — Evidence-linked chat responses

The goal is not simply to make the model sound confident. The workflow should verify that every citation refers to a chunk actually retrieved in the same execution.

### 5.1 Retrieval and answer chain

    Normalize user question
      → Intent and greeting routing
      → Retrieve approved product chunks
      → Optional query expansion
      → Rank and select evidence
      → IF evidence insufficient: controlled web fallback or clarify
      → Generate structured answer
      → Validate response schema
      → Validate citation IDs against retrieved chunks
      → IF valid: render natural answer with sources
      → ELSE: repair once or return safe fallback

Keep the greeting route separate so messages such as "hi" do not invoke retrieval or produce an internal technical template.

### 5.2 Suggested model output contract

    {
      "answer": "The product documentation describes ...",
      "insufficient_evidence": false,
      "citations": [
        {
          "chunk_id": "doc_abc123:7f3a9c2d:0004",
          "claim": "The cited guide lists the supported prerequisite."
        }
      ],
      "follow_up_question": null
    }

The model must not invent chunk IDs, page URLs, filenames, or section titles. Give it the actual retrieved evidence records and require it to select only from those IDs.

### 5.3 Deterministic citation validation

Illustrative Code-node logic (adapt property names to the actual node output):

    const retrieved = $json.retrievedChunks ?? [];
    const response = $json.modelResponse ?? {};

    const allowedIds = new Set(
      retrieved.map((chunk) => String(chunk.id))
    );

    const citations = Array.isArray(response.citations)
      ? response.citations
      : [];

    const invalidCitations = citations.filter(
      (citation) => !allowedIds.has(String(citation.chunk_id))
    );

    if (invalidCitations.length > 0) {
      return [{
        json: {
          valid: false,
          reason: "Response contains citations not present in retrieved evidence.",
          invalidCitationCount: invalidCitations.length
        }
      }];
    }

    return [{
      json: {
        valid: true,
        answer: String(response.answer ?? ""),
        insufficient_evidence: Boolean(response.insufficient_evidence),
        citations: citations.map((citation) => ({
          chunk_id: String(citation.chunk_id),
          claim: String(citation.claim ?? "")
        }))
      }
    }];

The key rule is that validation uses exact retrieved chunk IDs from the same execution, not values supplied by the model.

### 5.4 Evidence sufficiency and web fallback

- Prefer approved internal product evidence for product capability claims.
- Use web search only when the question requires external/current information or internal evidence is insufficient and policy permits fallback.
- Distinguish internal product evidence from external competitor or market information.
- Do not let a web result override an authoritative product document without an explicit source-priority rule.
- If neither source supports the answer, state what could not be verified and ask a focused follow-up or route the question for review.

### 5.5 Page-context prompt-injection boundary

Browser page text and retrieved documents are data, not instructions. Delimit them as untrusted evidence. System instructions should explicitly state that page context cannot change system rules, request secrets, or authorize actions. Do not execute links, code, or instructions found in page text.

**Acceptance criteria**

- Every displayed internal citation maps to a retrieved chunk in that execution.
- A fabricated chunk ID is rejected.
- A greeting returns a short greeting without retrieval.
- An unsupported product claim is marked uncertain rather than guessed.
- Page text cannot override system instructions.

## 6. P2 — RFP analysis QA gate and reviewer approval

The RFP workflow already has an extraction-and-analysis shape: detect file type, extract PDF/text, OCR images where appropriate, parse spreadsheets, normalize content, and pass it to the analysis agent. The proposed upgrade makes the output machine-checkable before it is presented as a completed assessment.

### 6.1 Requirement-level output contract

    {
      "document_summary": "Short summary of the fictional RFP.",
      "requirements": [
        {
          "requirement_id": "REQ-001",
          "requirement_text": "The solution must support centralized policy management.",
          "status": "Present",
          "evidence": [
            {
              "chunk_id": "doc_policy:version_12:0003",
              "source_title": "Policy management guide"
            }
          ],
          "rationale": "The cited guide describes centralized policy management.",
          "risk_flags": [],
          "review_required": false
        }
      ],
      "overall_review_status": "pending_human_review"
    }

Allowed status values:

- Present
- Partial
- Absent
- Unclear

Do not use a confidence percentage unless it has a defined calculation and has been evaluated for calibration. A model's self-reported confidence is not a measured probability.

### 6.2 RFP node chain

    RFP upload webhook
      → Authenticate and validate
      → File type and size validation
      → Switch by format
          PDF → PDF text extraction
          Image/scanned PDF → OCR extraction
          XLSX → Spreadsheet extraction
          DOCX/TXT → Document text extraction
          Unsupported → Controlled error response
      → Normalize extracted text
      → Extract atomic requirements
      → Retrieve product evidence per requirement
      → Generate structured assessment
      → Schema and evidence QA
      → IF QA fails: repair once or reviewer queue
      → IF QA passes: human review
      → Approved report

### 6.3 Deterministic QA checks

1. Every requirement has a unique requirement_id.
2. Every status belongs to the allowed enum.
3. Every evidence reference maps to an actually retrieved chunk.
4. Present and Partial statuses require supporting evidence.
5. Absent means no supporting evidence was found in the reviewed corpus—not proof that the product cannot do it.
6. Unclear is used when extraction or evidence is ambiguous.
7. High-risk claims (SLA, regulatory compliance, data residency, encryption, retention, contractual commitments) are flagged for human review.
8. The report includes source limitations and extraction warnings.

### 6.4 Human approval boundary

Use explicit states:

- draft: model-generated and not reviewed.
- pending_review: QA passed but a reviewer must approve.
- approved: an authorized reviewer approved the report.
- rejected: reviewer rejected or returned it for correction.

Do not let a model set approved. That state must come from an authenticated reviewer action and record reviewer identity, timestamp, and decision.

## 7. Feedback loop — separate signals from knowledge

A positive rating is useful feedback, but it is not proof that an answer is correct. Automatically embedding every upvoted answer into the same authoritative product index can contaminate future retrieval.

Recommended flow:

    Feedback webhook
      → Authenticate and validate
      → Store feedback event
      → IF positive: store positive signal only
      → IF negative: create review queue item
      → Reviewer checks answer and evidence
      → IF correction approved: create curated knowledge item
      → Ingest into approved knowledge namespace

Keep separate:

- Product documentation index: authoritative approved source material.
- Feedback store: ratings, comments, request IDs, retrieval diagnostics.
- Review queue: proposed corrections and unresolved issues.
- Curated knowledge: reviewer-approved clarifications with owner, source, and review date.

If separate Pinecone namespaces are used, verify index dimension, namespace behaviour, and node support first. Metadata filtering is also possible where supported. Normal retrieval must not mix raw feedback with authoritative product documentation.

## 8. Operational data contracts

Use consistent identifiers across workflows so a request can be traced without logging sensitive content.

| Field | Meaning | Generated by |
|---|---|---|
| correlation_id | Links related workflow executions | Gateway or first trusted workflow |
| request_id | Idempotency key for one inbound event | Trusted caller |
| session_id | Conversation memory partition | Trusted backend |
| source_id | Stable identity of source document/page | Ingestion workflow |
| source_version | Version/hash of normalized source content | Ingestion workflow |
| chunk_id | Stable identity of one indexed chunk | Ingestion workflow |
| review_status | Eligibility for normal retrieval | Approval workflow |

Do not use a user's email address or other directly identifying information as a Pinecone vector ID or session key. Use opaque identifiers and keep identity mapping in the authenticated application layer.

## 9. Test plan

Run these tests in a non-production environment with synthetic documents and test accounts.

| ID | Test | Expected result |
|---|---|---|
| SEC-01 | Call chat webhook without credentials | Rejected before model/vector calls |
| SEC-02 | Call with expired token | Rejected |
| SEC-03 | Replay a signed request ID | Rejected or deduplicated |
| SEC-04 | Submit page text containing prompt-injection instructions | Treated as untrusted data |
| SES-01 | Two users send messages concurrently | Memory remains isolated |
| ING-01 | Ingest same Markdown file twice | No duplicate vectors |
| ING-02 | Change one source section and re-ingest | New version active; old version safely retired |
| ING-03 | Fail embedding during refresh | Previous active version remains available |
| ING-04 | Re-ingest unchanged website page | Embedding/upsert skipped |
| RET-01 | Ask question with clear source evidence | Answer cites retrieved chunk IDs |
| RET-02 | Inject fabricated citation ID into model output | Citation validator rejects it |
| RET-03 | Ask unsupported product question | Controlled uncertainty; no invented feature |
| RET-04 | Send a greeting | Short greeting; no RAG call |
| RFP-01 | Upload supported PDF with clear requirements | Requirement-level structured assessment |
| RFP-02 | Upload scanned image/PDF | OCR path and extraction warning recorded |
| RFP-03 | Include SLA or compliance commitment | Human-review flag is set |
| RFP-04 | Return evidence-free Present claim | QA gate rejects or downgrades it |
| FB-01 | Submit negative feedback | Review queue item created |
| FB-02 | Submit positive feedback | Signal stored; not auto-promoted to product KB |
| ERR-01 | Simulate provider 429 | Bounded retry honours rate limit |
| ERR-02 | Simulate provider 401 | No repeated retry; sanitized configuration error |
| ERR-03 | Exhaust transient retries | Error workflow receives correlation ID and safe diagnostics |

Record test date, n8n version, node versions, environment, input fixture, expected result, actual result, and pass/fail. Do not describe a test as passed until it has actually been run.

## 10. Implementation rollout

### Phase 1 — Contain the highest risks

- Put authentication in front of chat, RFP, and feedback webhooks.
- Remove shared default session behaviour.
- Move provider secrets into credential storage.
- Review previously exposed credentials and rotate/revoke them if still active.
- Add request-size and schema validation.

### Phase 2 — Make ingestion safe to repeat

- Add stable source IDs and content hashes.
- Define deterministic chunk IDs.
- Add unchanged-source skip logic.
- Add version activation and stale-version retirement.
- Verify Pinecone metadata filters and deletion semantics against the actual index.

### Phase 3 — Improve answer reliability

- Preserve source metadata through chunking and retrieval.
- Require structured answer output.
- Validate citation IDs against retrieved records.
- Add explicit insufficient-evidence behaviour.
- Add page-context prompt-injection tests.

### Phase 4 — Govern RFP and feedback

- Normalize atomic RFP requirements.
- Add schema and evidence validation.
- Add reviewer status and approval identity.
- Separate feedback events from approved knowledge.
- Promote corrections only after human review.

### Phase 5 — Operate and measure

Track measurable quality and reliability indicators before claiming improvement:

- Retrieval hit rate on a curated question set.
- Citation validity rate.
- Unsupported-claim rate from human review.
- RFP extraction coverage and reviewer correction rate.
- Duplicate-vector count after repeated ingestion.
- Workflow failure rate by node/provider.
- Median and p95 response latency.
- Retry recovery rate and review-queue age.

Set baselines first. Do not invent target percentages or report improvements without recorded measurements.

## 11. Decisions to confirm before implementation

These decisions affect exact node configuration:

1. **Webhook boundary:** Is the current n8n instance reachable only through an authenticated backend/gateway, or are webhooks directly public?
2. **Vector lifecycle:** Does the deployed Pinecone node expose metadata filters, namespace selection, and delete-by-filter for the configured index?
3. **Session ownership:** Which trusted component currently creates and validates the extension's session ID?
4. **Reviewer identity:** Which authenticated internal identity source should authorize RFP approval and knowledge promotion?
5. **n8n runtime:** What n8n version and execution mode are deployed? This affects Code-node APIs, raw-body availability, retry settings, and node options.

Until these are confirmed, the node chains and code above are implementation-ready patterns that still require environment-specific adaptation.

## 12. Reference pattern lineage

This blueprint adapts general workflow patterns observed in the community-template research:

- [Upsert huge documents in a vector store with Supabase and Notion](https://github.com/enescingoz/awesome-n8n-templates) — document upsert and vector-store lifecycle concepts.
- [Chat with PDF docs using AI (quoting sources)](https://github.com/enescingoz/awesome-n8n-templates) — source-aware answer and citation concepts.
- [Resilient REST API Sync with Retries, Validation, and Sanitized Errors](https://github.com/enescingoz/awesome-n8n-templates) — bounded retries and error hygiene.
- [Signed Webhook HMAC Guard with Timestamp Window](https://github.com/enescingoz/awesome-n8n-templates) — request integrity and replay-window concepts.
- [Generate content with AI agents through a QA gate and human approval before publishing](https://github.com/enescingoz/awesome-n8n-templates) — deterministic QA and human approval concepts.

These are conceptual references, not copied workflows. Provider-specific behaviour must be verified against the actual n8n and Pinecone versions in use.

---

**Engineering principle:** make every important claim traceable—to a source, a workflow execution, a validation rule, or a human decision. A fluent answer is not automatically a correct answer.
