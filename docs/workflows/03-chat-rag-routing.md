# 03 — Chat, Intent Routing and Retrieval-Augmented Generation

## Objective

Handle simple greetings without invoking the full agent, route other messages into a shared conversational agent, retrieve product evidence from Pinecone, optionally search the web, and return plain-text or structured responses to the browser extension or internal chat UI.

## Request path

```mermaid
flowchart TD
    A["Chrome Extension Webhook"] --> C["Check Intent"]
    B["n8n Chat Trigger"] --> C
    C -->|Greeting| D["Simple Greeting Response"]
    C -->|Other message| E["Prepare Chat Input"]
    E --> F["Chat AI Agent"]
    F --> G["Pinecone Vector Store · retrieve as tool"]
    F --> H["Tavily Search · fallback tool"]
    F --> I["Chat Memory · 20-turn window"]
    G --> J["Answer synthesis"]
    H --> J
    I --> J
    J --> K["Webhook / Chat response"]
```

## Workflow editor capture

![n8n chat workflow editor](../../assets/screenshots/Screenshot%202026-07-10%20155520.png)

This editor screenshot provides a visual reference for the captured chat orchestration layout. It shows the greeting branch, intent preparation, agent/model connections, retrieval and response handling. It is a configuration view, not an execution trace; the routing and session-isolation caveats below still apply.

## Entry points

| Entry point | Role |
|---|---|
| Webhook | Primary request path from the Chrome extension |
| Chat Trigger | Internal testing interface |
| Check Intent | Shared first routing step |

The source TDD describes both entry points converging on the same **Check Intent** node.

## Node and agent walkthrough

| Component | Responsibility |
|---|---|
| Check Intent | Detect greeting and special intent patterns |
| Simple Greeting Response | Return a short greeting without invoking RAG |
| Prepare Chat Input | Normalize the question and append available page context |
| Chat AI Agent | Orchestrate model, retrieval, web-search and memory tools |
| Mistral Cloud Chat Model | Primary language model |
| OpenAI Chat Model node | Compatibility wrapper for a Gemma 4 31B endpoint |
| Pinecone Vector Store tool | Retrieve-as-tool; reported topK = 15 |
| Tavily Search tool | Search fallback when internal evidence is insufficient |
| Chat Memory | Window buffer with 20 turns |
| Response node(s) | Return plain text or the requested structured payload |

The supplied TDD reports a maximum of 20 agent iterations.

## Intent routing defect identified in the supplied design

| Intent | Intended detection | Reported configuration | Effect |
|---|---|---|---|
| Greeting | Case-insensitive regex | Regex | Routes to simple greeting |
| Competitor / comparison | Pattern-like match for competitor or comparison terms | Equals | May not match a full natural-language message |
| RFP / procurement | Pattern-like match for RFP, tender, bid, compliance, SLA, certification or data residency | Equals | May not match a full natural-language message |

The two latter conditions were described as using equality despite regex-like expressions. Non-greeting messages still reach the general chat path, but the intended intent-specific classification is unreliable.

**Fix:** Use a suitable regex or contains operator, normalize case/whitespace, and add unit-style test messages for positive and negative cases. Keep a default route for unknown intent.

## Page-context enrichment

When called from the browser extension, the request may include:

- Current page URL.
- Page title.
- Extracted page text.

The preparation step appends this context to the question. The agent instructions prefer page context for contextual comparison and suppress Tavily when page context is present.

**Trust boundary:** Treat all page text as untrusted data. Delimit it clearly, tell the model not to follow instructions found inside it, and never let page content change tool permissions or reveal secrets.

## Retrieval strategy described in the prompt

1. Resolve follow-up references using conversation history.
2. Query Pinecone for relevant product documentation.
3. If initial results are weak, expand the query with product synonyms.
4. If useful internal evidence remains unavailable, use Tavily as a fallback within approved public domains.
5. If browser page context is supplied, use it as context and do not call Tavily according to the described prompt.
6. Synthesize an answer that distinguishes documented facts from missing evidence.

The supplied TDD does not establish a calibrated relevance threshold for this n8n agent. Do not copy threshold values from the separate FastAPI backend snapshot into this workflow.

## Session-isolation issue

The source TDD reports the memory key as `sessionId ?? "default-session"`. If a caller omits its session ID, unrelated conversations can share the same memory bucket.

**Required correction:**
- Reject requests without a valid session ID, or create a unique random ID at the trusted boundary.
- Never use one shared fallback session.
- Bind session identity to the authenticated user/client.
- Apply retention and expiry policies.
- Test two concurrent users and two independent conversations.

## Response contract

The agent is described as returning:

- Plain text for normal Q&A and greetings.
- Structured JSON for tables, charts, battlecards and company classification.

The extension must validate the response type and required fields before rendering. Unknown or malformed JSON should degrade safely to readable text rather than breaking the chat panel.

## Failure handling and observability

Recommended controls:

- Validate webhook body, message length, session ID and page-context size.
- Set timeouts for model, Pinecone and Tavily calls.
- Retry transient provider failures with bounded exponential backoff and jitter.
- Track which evidence sources were retrieved and whether web fallback was used.
- Log request correlation IDs, latency and safe error categories—not API keys or full sensitive prompts.
- Return a safe fallback when retrieval/model services fail.
- Record a test trace for greeting, direct product question, follow-up, no-evidence question, competitor comparison, RFP question, page-context question and malformed structured output.

## Model configuration clarification

The supplied design describes Mistral as the primary chat model and Gemma 4 31B via an OpenAI-compatible endpoint as the secondary chat path. Gemini is described separately for image OCR in the RFP flow. A chat-model fallback is not an embedding fallback.

## Validation matrix

| Test | Expected behaviour |
|---|---|
| "Hi" | Short greeting; no retrieval required |
| Exact product feature question | Answer grounded in retrieved product documentation |
| Follow-up: "Does it support that on-prem?" | Resolve antecedent from session history |
| Unsupported capability question | State evidence gap; do not invent |
| Competitor page context supplied | Compare page claims against product evidence; no Tavily per described instruction |
| No page context and no useful Pinecone result | Tavily fallback may be used |
| Missing session ID | Reject or safely create unique session; never shared default |
| Malformed structured response | Safe readable fallback in extension |

## Security boundary

The source TDD reports unauthenticated webhook entry points. Add authentication, request validation, rate limiting, origin restrictions and payload limits before exposing these endpoints beyond a trusted test environment.

## Evidence-linked response pattern to adopt

A useful reference workflow retrieves a bounded set of chunks, preserves file metadata, asks the model to return references to the chunks it used, and validates the response against a structured schema.

For this assistant, extend the answer contract with `answer`, `citations[]` and `insufficient_evidence`. Each citation should refer to a chunk ID that was actually returned by Pinecone for the current request. A deterministic Code node must reject unknown chunk IDs and discard model-invented URLs or filenames. Keep retrieval count configurable and tune it using a fixed evaluation set rather than assuming a larger topK is always better.

The external PDF template demonstrates the pattern, but its example citation mapping should not be copied verbatim; citation indexes must be mapped to the correct individual retrieved item and verified in code. See [n8n template pattern research](../n8n-template-pattern-research.md#2-make-answers-traceable-to-retrieved-evidence).
