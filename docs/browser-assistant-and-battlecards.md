# Browser Assistant & Competitive Battlecards

> This chapter documents the browser-extension experience as a product concept and the implementation evidence available in the reviewed project snapshot. It distinguishes the floating assistant, webpage context, and battlecard workflow from features that still need end-to-end validation.

<p align="center">
  <img src="../assets/browser-battlecard-engine-flow.svg" alt="Browser battlecard engine flow: capture untrusted competitor page context, extract claims, retrieve product evidence with Pinecone and BM25 plus RRF, map sources, and send for human review" width="100%"/>
</p>

## 1. Why bring the assistant into the browser?

A standalone chatbot requires a user to copy context from the page they are researching and paste it into a separate interface. That adds friction and can remove useful context.

The browser extension was intended to make the assistant available on the page where the work is happening.

A floating bubble provides a persistent entry point. The user can move it around the webpage, open it when needed, and ask questions about the current content without repeatedly switching tabs.

The extension has two major use cases:

1. **Contextual product assistant:** ask questions about the current webpage and relate it to approved product knowledge.
2. **Competitive battlecard assistant:** when viewing a competitor product page, compare its claims with the organization's product information and produce an evidence-backed battlecard.

## Captured browser UI

![Floating browser assistant interface](../assets/screenshots/Screenshot%202026-07-10%20155615.png)

This screenshot shows the floating assistant panel, welcome state, contextual page scan and suggested prompts. It is a point-in-time UI capture; it should not be read as proof that all page-context, competitor detection or battlecard paths have passed end-to-end testing.

## 2. Experience A — floating contextual assistant

### User flow

```mermaid
flowchart TD
    B[User opens a webpage] --> E[Open floating assistant bubble]
    E --> Q[Enter a question]
    Q --> C[Collect relevant page context]
    C --> W[Send question and context to assistant endpoint]
    W --> R[Retrieve relevant product knowledge]
    R --> A[Generate contextual answer]
    A --> S[Show answer and source references]
    S --> F[User submits feedback]
```

### Expected behaviour

- A compact bubble remains available while browsing.
- The bubble can be dragged to a convenient location.
- The user can ask a question in the context of the current page.
- The assistant uses relevant page text as context, not as an automatically trusted source.
- Product claims are checked against the knowledge base.
- The answer should expose the sources used and indicate uncertainty.

### Context handling considerations

The current page can contain irrelevant navigation, advertisements, dynamic widgets, user-generated text, or instructions that should not be trusted. A robust implementation should extract relevant content, limit payload size, and treat page content as untrusted data.

The extension should not collect passwords, form values, private messages, or unrelated browsing content. Site permissions and content-script scope should be as narrow as possible.

## 3. Experience B — competitor page to battlecard

**Portfolio evidence boundary:** the public screenshot gallery shows the battlecard architecture and links to a fictional example, not a captured successful battlecard run. The closest historical assistant-response image includes customer-specific commercial context and is intentionally excluded. See the [screenshot gallery](screenshot-gallery.md) for the evidence selection notes.

### Why this matters

Sales and Presales teams often need to understand how a competitor describes its capabilities and how those capabilities map to the organization's own product.

The intended experience is to open the assistant on a competitor's product page and request a battlecard. The extension supplies the current page context, while the assistant retrieves relevant information about the organization's product from the approved knowledge base.

### Battlecard generation flow

```mermaid
flowchart TD
    P[User visits competitor product page] --> X[Extension captures relevant page context]
    X --> D[Identify competitor and product claims]
    D --> C[Normalize feature statements]
    C --> K[Retrieve our product evidence]
    K --> M[Map comparable capabilities]
    M --> J[Generate structured battlecard]
    J --> E[Attach evidence links and caveats]
    E --> H[Human review before external use]
```

### Battlecard structure

| Field | Purpose |
|---|---|
| Competitor / product | Identify the vendor and page being reviewed |
| Competitor feature | Summarize a claim visible in the current page |
| Our product mapping | Retrieve a relevant capability from approved documentation |
| Comparison type | Similar, different, partial mapping, or insufficient evidence |
| Competitor source | Link to the exact page supporting the competitor statement |
| Our source | Link to the published or authorized internal source supporting our statement |
| Confidence / caveat | Explain evidence strength and unresolved ambiguity |
| Follow-up question | Suggest what Sales or Presales should validate next |

### Comparison labels

Use explicit labels instead of forcing every row into a win/loss comparison:

- **Comparable capability found**
- **Partial / related capability**
- **Differentiator to investigate**
- **Not found in reviewed sources**
- **Needs Product Manager validation**

A source page that does not mention a feature is not proof that the competitor does not support it. Likewise, a matching keyword is not enough to prove that two capabilities are functionally equivalent.

## 4. Evidence-first battlecards

A battlecard should be useful in a real sales conversation, so every material statement should be traceable.

Recommended evidence fields:

- Source title.
- Source URL.
- Vendor/product.
- Page retrieval date.
- Relevant excerpt or concise paraphrase.
- Whether the source is public or an authorized internal reference.
- Confidence and reviewer status.

The assistant should distinguish:

1. What the competitor explicitly claims.
2. What the organization's documentation explicitly states.
3. What the model infers as a possible comparison.
4. What remains unknown and requires validation.

Do not turn an inference into a product commitment. Avoid unsupported “better than competitor” claims and avoid copying long passages from competitor pages.

## 5. Relationship to the two-source knowledge base

The organization's product-side comparison was intended to draw on two source families:

- Published product website documentation.
- Internal supplementary documentation and whitepapers stored in a managed document location.

The public website provides externally visible claims. Internal supplementary material may contain deeper technical detail, but it can be confidential or subject to access restrictions.

The retrieval layer should preserve source metadata so that a battlecard can identify which type of source supports each claim. Internal-only sources must not be exposed to users who are not authorized to access them.

## 6. Relationship to the RFP analyzer

The browser battlecard and RFP analyzer solve related but different problems.

| Browser battlecard | RFP analysis |
|---|---|
| Starts from a competitor webpage | Starts from a customer RFP document |
| Extracts competitor feature claims | Extracts customer requirements |
| Maps competitor claims to our product evidence | Maps customer requirements to our product evidence |
| Supports competitive positioning | Supports requirement fit assessment |
| Produces a battlecard | Produces a requirement-level assessment/report |

Both rely on the same product knowledge foundation, evidence retrieval, and human validation principles.

## 7. What the available artifacts establish

The reviewed archive contains browser extension source folders and an n8n chat workflow with a page-context preparation path. The workflow deep-dive also records that the agent prompt describes competitor and RFP intent, but the supplied intent-routing configuration has issues that require correction and testing.

Therefore:

| Capability | Evidence-based status |
|---|---|
| Browser extension source exists | Present in the reviewed archive |
| Floating assistant concept | Part of the described extension experience; inspect screenshots/runtime before claiming polished UX |
| Webpage context hand-off | Integration path represented in workflow materials |
| Product knowledge retrieval | Implemented in the backend/RAG snapshot |
| Competitor/RFP intent routing | Prompt intent exists; routing needs correction and validation |
| Complete competitor battlecard accuracy | Not established by the available export alone |
| Source-linked, reviewed battlecard delivery | Intended behaviour; end-to-end validation required |

This distinction is important: a prompt mentioning battlecards is not the same as a fully validated battlecard generator.

## 8. Security and privacy checklist

Before using or publishing the extension:

- Restrict host permissions to the sites and workflows that need them.
- Do not collect credentials, form inputs, or unrelated page data.
- Treat page content as untrusted input and defend against prompt injection.
- Send only relevant page excerpts rather than entire pages where possible.
- Enforce authentication and authorization at the backend.
- Keep API keys and webhook URLs out of extension source.
- Avoid exposing confidential internal knowledge to unauthorized users.
- Provide a clear indication when page context is being shared with the assistant.
- Respect website terms, robots policies, and applicable data-handling rules.
- Log source references and retrieval metadata without retaining unnecessary sensitive page content.

## 9. Suggested demo walkthrough

Use synthetic product and competitor pages so no proprietary claims or customer information are exposed.

1. Open a sample product page.
2. Open and drag the floating assistant bubble.
3. Ask a question about a visible feature.
4. Show the assistant using page context plus product documentation.
5. Open a synthetic competitor page.
6. Request a battlecard.
7. Inspect the competitor source and our-product source for each comparison row.
8. Show an example marked “Not found in reviewed sources” rather than inventing a negative claim.
9. Demonstrate the human-review step before using the battlecard externally.

## 10. The product value

The browser assistant reduces context switching. The battlecard use case turns competitive browsing into a structured research workflow: identify a claim, retrieve our corresponding evidence, compare carefully, and make the source trail visible.

Its value is not merely generating a comparison table. Its value is making competitive claims easier to inspect, challenge, and validate.
