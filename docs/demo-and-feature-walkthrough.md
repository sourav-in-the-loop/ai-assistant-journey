# Product Demonstration & Feature Walkthrough

> This is a **synthetic demonstration script** designed to explain the product experience in a portfolio review. The sample vendors, features, documents, questions, and evidence references below are fictional. They do not describe a real product or prove that every screen or integration is currently operational.

<p align="center">
  <img src="../assets/demo-walkthrough.svg" alt="Four-stage product walkthrough: product question, RFP analysis, browser battlecard, and feedback loop" width="100%"/>
</p>

## 1. What this demo is meant to communicate

The project began as an attempt to reduce repeated internal coordination around product questions and RFPs. The broader assistant brings four related experiences together:

1. Ask a product question and receive an evidence-backed answer.
2. Upload an RFP and assess each requirement against available product information.
3. Browse a competitor page and prepare a source-linked comparison.
4. Submit feedback and identify knowledge gaps for future improvement.

All four experiences rely on a common knowledge foundation: published product information plus approved supplementary documentation, prepared for retrieval.

## 2. Demo environment and fictional data

Use a small synthetic knowledge base rather than internal product documents.

| Demo asset | Fictional content |
|---|---|
| Product | **Northstar Endpoint** |
| Competitor | **AsterGuard Security** |
| Published source | `northstar-public-product-guide.md` |
| Supplementary source | `northstar-admin-reference.md` |
| Competitor page | `asterguard.example/features` (illustrative URL only; do not treat as a live source) |
| RFP | `sample-endpoint-security-rfp.docx` |
| Product version | `Northstar Endpoint 4.2` (fictional) |

The sample files should contain a handful of clearly stated capabilities, limitations, and unknowns. This makes it possible to demonstrate both a supported answer and an honest uncertainty result.

**Do not use real customer RFPs, internal product documentation, actual competitor claims, or credentials in a public demo.**

## 3. Walkthrough A — Ask a product question

### Scenario

A Support analyst receives this internal question:

> “Does Northstar Endpoint support centralized policy management for remote devices?”

### Intended system flow

```mermaid
flowchart TD
    Q[User asks a product question] --> I[Identify intent and session]
    I --> R[Retrieve dense vector candidates]
    I --> K[Retrieve BM25 keyword candidates]
    R --> F[Combine rankings with RRF]
    K --> F
    F --> C[Build evidence context]
    C --> G[Generate a grounded response]
    G --> S[Return answer with source references]
    S --> H[Human checks if needed]
```

### Example response shape

The following is a **mock response**. It illustrates the expected style; it is not a result from a live query.

> **Answer:** The available Northstar documentation describes centralized policy management. The supplementary administration reference also describes policy assignment for managed remote devices.
>
> **Evidence reviewed:**
> - `northstar-public-product-guide.md` — “Policy Management” section.
> - `northstar-admin-reference.md` — “Remote Device Administration” section.
>
> **Review note:** Confirm the supported remote-device conditions in the current approved product documentation before communicating a customer commitment.

### What to point out

- The assistant uses retrieved evidence rather than relying only on model memory.
- The answer keeps source provenance visible.
- Supplementary material can add detail that is not present in the public guide.
- The user can decide whether the question needs Product Manager review.
- A source link is useful only if it resolves to the correct, authorized source.

### Failure case worth demonstrating

Ask a question that is deliberately not covered:

> “Does Northstar Endpoint support a feature called Quantum Device Lock?”

Expected behaviour: the assistant should say that the feature was **not found in the reviewed sources** and request validation. It should not invent a feature or automatically conclude that the product does not support it.

## 4. Walkthrough B — Analyse an RFP

### Scenario

A Presales analyst receives a fictional endpoint-security RFP containing requirements such as:

- Centralized policy management.
- Reporting for endpoint security events.
- Support for a specified operating-system release.
- Integration with a named third-party platform.

### Intended system flow

```mermaid
flowchart TD
    U[Upload RFP document] --> P[Extract text and table content]
    P --> N[Identify and normalize requirements]
    N --> L[Process requirements]
    L --> R[Retrieve product evidence per requirement]
    R --> J[Assess evidence and assign verdict]
    J --> O[Create structured findings]
    O --> H[Human review and corrections]
    H --> X[Prepare validated response material]
```

### Example assessment matrix

The entries below are illustrative. They are not real product assessments.

| ID | Fictional requirement | Example verdict | Evidence / review note |
|---|---|---|---|
| R-01 | Centralized policy management | Present | A matching statement exists in the fictional public product guide. |
| R-02 | Advanced reporting with a specific export format | Partial | General reporting is documented; the requested export format is not confirmed. |
| R-03 | Support for a named legacy operating-system release | Unclear | The sample knowledge base does not contain enough version-specific evidence. |
| R-04 | Integration with an external platform | Absent in reviewed sample | No supporting integration statement appears in the synthetic documents; this is not proof of a real product limitation. |

### How to explain the verdicts

| Verdict | Meaning in the workflow |
|---|---|
| **Present** | The reviewed evidence supports the requirement. |
| **Partial** | The evidence supports only part of the requirement or a qualified version. |
| **Absent** | The reviewed evidence indicates that the requirement is not supported. |
| **Unclear** | The evidence is insufficient, ambiguous, or requires a subject-matter expert. |

A crucial distinction: **no retrieved evidence is not automatically evidence of absence**. In a real RFP, a reviewer must inspect the sources and confirm the verdict before it is used in a bid response.

### What to point out

- The RFP is broken into individual requirements rather than treated as one long prompt.
- Each requirement is assessed against retrieved product evidence.
- Structured verdicts make gaps easier to review.
- Unclear requirements remain visible instead of being forced into a confident answer.
- Human review is part of the process, not an optional afterthought.

## 5. Walkthrough C — Browser assistant and competitor battlecard

### Scenario

A Sales or Vendor Management user is browsing a fictional competitor feature page for AsterGuard Security. They open the floating assistant and request:

> “Compare the capabilities on this page with Northstar Endpoint and prepare a battlecard.”

### Intended system flow

```mermaid
flowchart TD
    W[User opens competitor webpage] --> E[Extension captures relevant page context]
    E --> C[Extract competitor claims]
    C --> N[Normalize feature statements]
    N --> R[Retrieve Northstar product evidence]
    R --> M[Map comparable capabilities]
    M --> B[Generate structured battlecard]
    B --> S[Attach source references and caveats]
    S --> H[Human validates before external use]
```

### Example battlecard

All rows below are fictional examples of output structure—not actual competitor research.

| Competitor page claim | Our product evidence | Comparison label | Follow-up |
|---|---|---|---|
| “Centralized policy control” | Northstar public guide documents centralized policy management | Comparable capability found | Validate scope and supported deployment modes. |
| “Automated response playbooks” | No matching statement in the sample Northstar documents | Not found in reviewed sources | Ask Product whether this capability exists or is documented elsewhere. |
| “Cross-platform event reporting” | Sample guide describes reporting, but not all requested platform details | Partial / needs validation | Confirm supported platforms and report coverage. |

### What a useful battlecard should include

- Competitor and product name.
- Page URL and date reviewed.
- Concise competitor claim.
- Corresponding product evidence, if available.
- Comparison label and confidence caveat.
- Open questions for Product or Presales.
- Source links for both sides.

**Never turn a missing document match into a claim that the product lacks a feature.** Also avoid unsupported “we are better” statements. A battlecard is a research aid that helps a person ask better questions and verify positioning.

## 6. Walkthrough D — Feedback and knowledge freshness

### Feedback loop

After receiving an answer, the user can submit a positive or negative rating and an optional comment.

Example negative feedback:

> “The answer did not mention the operating-system limitation.”

The feedback workflow is intended to:

1. Receive the rating and comment.
2. Normalize the message/session details.
3. Send the feedback to the backend.
4. Log the feedback in a spreadsheet.
5. Route negative feedback to an alert/review path.
6. Let a person investigate the source content, retrieval results, and generated response.

A negative rating does not automatically identify the root cause. The reviewer must determine whether the issue came from missing documentation, chunking, retrieval, prompt behaviour, or an incorrect answer.

### Freshness loop

A separate scheduled workflow requests a documentation freshness check. The intended process identifies new, changed, removed, and unchanged pages and triggers re-ingestion where appropriate.

The reviewed n8n export includes a formatted crawl summary, while downstream notification delivery is represented by a placeholder. Do not demonstrate Slack/email notifications as operational unless those integrations have been configured and tested.

## 7. Suggested live-demo script

A concise 7–10 minute portfolio walkthrough can follow this order:

| Time | What to show | What to explain |
|---|---|---|
| 0:00–1:00 | The problem and product journey | Why teams need product answers and RFP support |
| 1:00–3:00 | Product question scenario | Two source families, hybrid retrieval, source-backed answers |
| 3:00–5:00 | RFP assessment example | Requirement extraction, four verdicts, evidence, human review |
| 5:00–7:00 | Browser battlecard scenario | Page context, competitor claims, product evidence, caveats |
| 7:00–8:00 | Feedback and freshness | How weak answers and changing documentation can be surfaced |
| 8:00–10:00 | Architecture and lessons | n8n orchestration, FastAPI services, retrieval decisions, limitations |

If a live environment is unavailable, present the synthetic diagrams and clearly labelled mock outputs. Do not imply that a mock response came from a running system.

## 8. What is implemented versus what this walkthrough illustrates

This table prevents the portfolio demo from overstating implementation status.

| Area | Evidence-based status | What a public demo may show |
|---|---|---|
| FastAPI and RAG backend | Present in the reviewed source snapshot | Architecture and a reproducible local run, once configured |
| Dense + BM25 retrieval with RRF | Present in the reviewed backend snapshot | Retrieval explanation and test query, if reproducible |
| RFP parsing and verdicts | Present in the reviewed backend snapshot | Synthetic RFP and a validated local output, once run |
| n8n chat / ingestion / feedback / freshness / weekly digest | Workflow exports present; some integrations are placeholders | Sanitized workflow diagrams and configuration explanation |
| Browser extension | Extension source folders present | Screenshots or a recorded run only after end-to-end verification |
| Complete competitor battlecard flow | Not established by source presence alone | Mock battlecard clearly labelled as illustrative until validated |
| Automated reuse of highly rated answers | Not established by reviewed artifacts | Explain as a future feedback-informed retrieval idea, not a current feature |
| Production deployment and measured business impact | Not established | Discuss validation plan, not claimed results |

## 9. Demo-readiness checklist

Before recording or presenting a live demo:

- [ ] Use synthetic, approved documents only.
- [ ] Confirm that all API keys, webhook URLs, internal endpoints, and tenant identifiers are removed from visible screens.
- [ ] Verify that the backend and required services start successfully.
- [ ] Confirm the exact source documents used for each example answer.
- [ ] Run the sample product question and inspect the retrieved chunks.
- [ ] Run the sample RFP and manually validate every displayed verdict.
- [ ] Test the extension on a controlled sample webpage.
- [ ] Verify that competitor claims and product claims have separate source references.
- [ ] Test positive and negative feedback paths, including webhook response behaviour.
- [ ] Label screenshots, mock outputs, and planned features accurately.
- [ ] Keep a fallback recording or static walkthrough available if live provider APIs are unavailable.

## 10. The message to leave with the viewer

The project is an attempt to make product knowledge operational: collect it from approved sources, retrieve it when teams need it, structure complex requirements, compare claims carefully, and use feedback to improve the process.

The most important design principle is **evidence before confidence**. The assistant should make internal teams faster and better informed without pretending that an AI-generated answer replaces product expertise.
