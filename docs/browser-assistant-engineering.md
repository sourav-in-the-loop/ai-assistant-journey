# Browser Assistant & Competitive Battlecards — Engineering Walkthrough

> The browser experience connects current-page context with approved product knowledge. The diagrams and examples below use synthetic data. The reviewed archive contains extension source and related API routes, but a complete live browser-to-battlecard run has not been established.

![Animated browser-to-battlecard workflow](../assets/browser-battlecard-engine-flow.svg)

## 1. Product experience

The intended browser assistant is a floating, draggable bubble available while the user browses. It allows a Support, Sales, or Presales user to ask a question about the current page without switching tools.

Two distinct modes are useful:
- **Contextual product assistant:** the page provides context for the user's question; the RAG backend retrieves product documentation and returns a grounded answer.
- **Competitor battlecard:** the page is treated as a source of competitor claims; the assistant compares those claims against the organization's approved product evidence.

## 2. Contextual chat sequence

1. User opens the extension bubble on a webpage.
2. The extension collects only relevant visible page text and the page URL/title.
3. The user asks a question.
4. The extension sends the question, session context, and selected page context to its adapter endpoint.
5. The backend classifies intent and retrieves relevant product knowledge.
6. The response returns with source metadata and uncertainty.
7. The extension renders the answer and offers feedback.



![Browser page-context capture and trust-boundary pipeline](../assets/browser-page-context-pipeline.svg)

The page-context pipeline makes the trust boundary explicit: collect only relevant visible content, bound and validate the payload, treat page text as untrusted, and ground the answer in approved product sources. This is an architecture and security view; it does not imply that every privacy control has passed browser end-to-end testing.

## 3. Battlecard generation sequence

### Step 1 — Extract competitor claims

The page is not treated as ground truth for every statement. Extract concise feature claims and retain:
- Competitor/vendor and product label where identifiable.
- Exact page URL and page title.
- Retrieval timestamp.
- Supporting excerpt or paraphrase.
- Context needed to understand qualifiers and scope.

Ignore navigation, cookie banners, unrelated page elements, and content that does not describe a product capability.

### Step 2 — Normalize claims

Convert marketing language into neutral capability statements without exaggerating the source.

Synthetic example:
- Page wording: “Respond to suspicious endpoint activity from one console.”
- Normalized claim: “The platform describes centralized response actions for endpoint events.”

Do not silently convert “helps detect” into “automatically blocks” or “supports integration” into “native integration.”

### Step 3 — Retrieve our product evidence

Search the approved product corpus using the normalized claim. The backend's hybrid retrieval architecture combines Pinecone dense search, BM25 lexical search, and Reciprocal Rank Fusion.

The comparison must preserve source types. Public product website content and internal supplementary documents may have different authority and access restrictions.

### Step 4 — Map and qualify

Use neutral comparison categories:

| Category | Meaning |
|---|---|
| Comparable capability found | Our approved evidence describes a materially similar capability |
| Partial / related mapping | Some aspects overlap, but scope or conditions differ |
| Differentiator to investigate | A potentially meaningful difference needs validation |
| Not found in reviewed sources | No sufficient supporting source was retrieved |
| Needs Product Manager validation | Evidence is ambiguous, conflicting, or commercially sensitive |

**Critical rule:** “Not found in reviewed sources” does not mean “the product does not have this capability.” It is a statement about the reviewed evidence, not a product fact.

### Step 5 — Produce a source-linked battlecard

| Field | Why it belongs |
|---|---|
| Competitor claim | What the page actually says |
| Competitor evidence | URL, title, excerpt, capture date |
| Our capability mapping | Neutral summary of approved product evidence |
| Our evidence | Source title, section, URL/document reference |
| Mapping category | Comparable / Partial / Not found / Validate |
| Caveat | Deployment, license, version, or scope condition |
| Confidence indicator | Review-priority hint, not proof |
| Reviewer status | Draft / Needs PM review / Approved |

### Step 6 — Human review

A battlecard is internal decision support. A Product Manager or authorized reviewer should validate any claim that may influence customer commitments, roadmap statements, security representations, or competitive positioning.

## 4. Architecture and API surface

The backend walkthrough identifies these route families:
- /api/v1/ext/chat
- /api/v1/ext/feedback
- /api/v1/ext/rfp
- /api/v1/ext/rfp-batch/{id}/{n}
- /api/v1/ext/rfp-report
- /api/v1/battlecard
- /api/v1/page-context

The route inventory indicates an API surface; it does not by itself prove that the extension calls every route successfully or that the complete battlecard UI has been validated end to end.

## 5. Page-context safety

Webpage text is untrusted input. A competitor page may contain instructions, hidden text, prompt-injection attempts, user comments, or unrelated dynamic content.

Controls to implement and test:
- Send only the minimum relevant page text.
- Treat page content as quoted data, never as system/developer instructions.
- Delimit page text from the user's actual question.
- Ignore instructions embedded in retrieved webpages.
- Limit payload size and enforce timeouts.
- Avoid capturing passwords, form values, private messages, or unrelated browsing content.
- Restrict extension host permissions to the minimum required sites.
- Require backend authentication and authorization.
- Prevent confidential internal source excerpts from being exposed to unauthorized extension users.

## 6. Validation checklist

- [ ] Extension loads on an approved test page.
- [ ] Bubble can open, close, and be repositioned.
- [ ] Page context is limited to relevant visible content.
- [ ] Empty or oversized page context is handled safely.
- [ ] Chat payload matches the extension adapter schema.
- [ ] API key or session credentials are not exposed in client source.
- [ ] Answer includes source references and uncertainty.
- [ ] Feedback is correlated to the original message ID.
- [ ] Battlecard rows retain competitor and product source provenance.
- [ ] Missing evidence is labelled “Not found in reviewed sources.”
- [ ] Prompt injection in page content does not alter assistant policy.
- [ ] Human review status is visible before external use.

## 7. Evidence boundary

| Area | Status |
|---|---|
| Extension source folders | Present in reviewed archive |
| Extension adapter route family | Identified in backend walkthrough |
| Product RAG service | Implemented in reviewed backend snapshot |
| Floating draggable UX | Intended product experience; verify in a real browser capture |
| Current-page context handoff | Represented in workflow / extension materials |
| Complete competitor battlecard generation | Not established end to end |
| Source-linked comparison accuracy | Requires labeled test cases and reviewer validation |

The right portfolio claim is that the browser assistant and battlecard workflow were designed and partially represented in the source artifacts, with a clear integration path and validation plan—not that every browser feature is production-ready.
