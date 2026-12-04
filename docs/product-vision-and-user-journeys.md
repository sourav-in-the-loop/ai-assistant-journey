# Product Vision: From an RFP Bot to an AI Product & Competitive Intelligence Assistant

> This document explains the problem the project set out to solve, how its scope evolved, who it was designed to help, and how its major capabilities fit together. It deliberately separates the original intention from implementation evidence in the available project snapshot.

<p align="center">
  <img src="../assets/product-journey-map.svg" alt="Product journey from the original support escalation problem through the knowledge foundation, assistant capabilities, RFP analysis, and competitive intelligence" width="100%"/>
</p>

## 1. The problem behind the project

The project began with a practical internal coordination problem.

When an organization evaluates or uses a technical product, customers and internal teams repeatedly need precise answers about product capabilities, configurations, integrations, deployment options, and security requirements. The information may exist, but it is spread across public documentation, internal reference material, whitepapers, and the knowledge held by individual subject-matter experts.

A common support path looks like this:

1. A customer asks a product or security-related question.
2. Support searches the available documentation.
3. If the answer is unclear or incomplete, the question is escalated to a Product Manager or another subject-matter expert.
4. The expert investigates and verifies the technical position.
5. Support communicates the answer back to the customer.

The same dependency appears during RFP and presales work. A prospect shares a detailed requirement document, the organization must determine which requirements are met, partially met, unsupported, or unclear, and the findings may need input from Product, Sales, Presales, and Vendor Management.

This creates avoidable waiting, repeated research, fragmented knowledge, and inconsistent answers.

### The intended outcome

Build an internal AI-assisted workspace that helps teams find product knowledge, analyse RFP requirements, and understand competitive positioning—with traceable evidence and human review where needed.

The goal is to reduce repetitive information gathering and unnecessary hand-offs, not to remove expert accountability or automatically make customer commitments.

## 2. Who the system is designed to support

| User / team | Typical need | How the assistant helps |
|---|---|---|
| Customer-facing Support | Answer product questions accurately | Retrieve relevant product information and source references |
| Product Managers | Handle escalations and validate technical claims | Review evidence-backed draft answers and identify documentation gaps |
| Sales / Presales | Understand customer requirements and product fit | Organize RFP requirements and surface relevant product capabilities |
| Vendor Management | Compare vendors and maintain competitive awareness | Summarize competitor capabilities and changes with source links |
| Internal product teams | Find information spread across multiple documents | Search a unified knowledge layer from approved sources |

The assistant is primarily an internal decision-support tool. A human remains responsible for approving claims that are sent externally or used in a bid.

## 3. How the scope evolved

The first goal was a relatively focused EPP RFP bot. As the problem was explored, it became clear that RFP analysis depended on a broader product-knowledge foundation and that the same information could support support teams, presales, and competitive research.

The project therefore evolved from a single bot into a set of connected capabilities:

- Product knowledge question answering.
- RFP requirement extraction and fit assessment.
- Evidence-backed answer generation.
- Optional Product Manager review.
- Feedback collection and answer-quality monitoring.
- Competitive intelligence research.
- Browser-based page-context assistance.
- Competitor battlecard generation.

The platform exploration is documented separately in [Platform Evolution](evolution.md). The key design lesson was to choose tools based on customization, source handling, extensibility, cost, and control—not simply because a tool could produce a quick chatbot demo.

## 4. The two-source knowledge foundation

The knowledge layer was designed around two complementary source families.

### Source A — published product website

Public product documentation and selected website pages provide the published, externally available product position.

The intended pipeline is:

1. Crawl or fetch approved documentation URLs.
2. Extract page content and convert it into a clean text/Markdown representation.
3. Preserve source URLs and useful page metadata.
4. Split content into retrievable chunks.
5. Generate embeddings and index the content.
6. Refresh the index when the source pages change.

### Source B — internal supplementary documentation

Some useful product knowledge may not be published publicly. The project also used curated internal documents and improved Markdown material collected from internal product knowledge.

The intended pipeline is:

1. Store approved supplementary documents in a managed cloud folder.
2. Discover and filter supported files, especially Markdown.
3. Download and decode the file content.
4. Preserve filename, section, and source-type metadata.
5. Send the content to the backend ingestion API.
6. Chunk, embed, and index it for retrieval.

These sources are complementary, not interchangeable. Public pages represent published information; internal material can add depth but may have access, confidentiality, or approval constraints. A public portfolio must never include the original internal documents.

### Unified retrieval

The two source families are indexed so that a question can retrieve relevant evidence from the available knowledge base. Metadata should preserve where each chunk came from, allowing the system to show the source and distinguish published from supplementary information.

The project implementation notes describe a hybrid retrieval approach using dense vector search and BM25 keyword retrieval, combined with Reciprocal Rank Fusion (RRF). See [RAG Engineering Deep Dive](rag-deep-dive.md).

## 5. Core user journey: product question to verified response

The assistant is intended to support the internal team before a response reaches a customer.

```mermaid
flowchart TD
    Q[Internal user enters a product question] --> R[Retrieve relevant website and internal evidence]
    R --> A[Generate a grounded draft answer]
    A --> S[Attach source references and uncertainty]
    S --> H{Does this answer need expert review?}
    H -->|Yes| PM[Product Manager / subject-matter review]
    H -->|No| INT[Internal user reviews the draft]
    PM --> INT
    INT --> C[Customer-facing team prepares the response]
    C --> F[Collect answer feedback]
    F --> M[Review quality signals and documentation gaps]
```

### What makes the response useful

A useful response should:

- Answer the question directly.
- Be based on retrieved product evidence rather than model memory alone.
- Link to the source pages or approved references used.
- Distinguish confirmed information from uncertainty.
- Avoid inventing unsupported features, specifications, or commitments.
- Make it possible for a human reviewer to inspect the supporting evidence.

### Human review is flexible

The intended process does not require every answer to be routed to a Product Manager. Internal users can decide when a response needs expert validation—for example, when the answer is ambiguous, high impact, not covered by published documentation, or likely to create a customer commitment.

## 6. Core user journey: RFP analysis

An RFP is not just a general product question. It is a collection of customer-specific requirements that need to be evaluated systematically.

The intended flow is:

1. Receive an RFP document.
2. Extract text and table content from supported formats.
3. Identify and organize individual requirements.
4. Retrieve product documentation relevant to each requirement.
5. Assess each requirement against available evidence.
6. Produce a structured result with evidence and confidence.
7. Flag unclear or unsupported areas for human review.

The implementation's documented verdict vocabulary is:

| Verdict | Meaning |
|---|---|
| **Present** | Available evidence indicates the requirement is supported |
| **Partial** | The product appears to meet only part of the requirement |
| **Absent** | Reviewed evidence indicates the requirement is not supported |
| **Unclear** | Available evidence is insufficient to make a reliable determination |

An **Absent** verdict must not be inferred merely because retrieval failed. The distinction between “not supported” and “not found in the reviewed sources” is important. RFP findings are decision support and must be validated before bid submission or customer commitment.

## 7. Core user journey: browser assistant and competitor battlecards

The browser extension extends the assistant from a standalone chat experience into the context of the page an internal user is already viewing.

### A. Floating, draggable assistant

The concept uses a small floating bubble that can be opened on a webpage and moved around the screen. The user can ask questions without leaving the current page.

The page context can help the assistant understand what the user is looking at. For example, a user viewing a product feature page can ask how that capability maps to the organization's own product documentation.

The intended context-aware flow is:

1. Read the current page context available to the extension.
2. Send the relevant page text and user question to the assistant.
3. Retrieve matching evidence from the product knowledge base.
4. Generate a contextual answer with supporting sources.

The extension should send only the minimum relevant page content needed for the task and should respect access controls and site policies.

### B. Competitor website → battlecard

A particularly important use case is opening the floating assistant while browsing a competitor's product website.

The assistant is intended to:

1. Identify the competitor and product context from the current page.
2. Extract relevant competitor feature claims from the page.
3. Retrieve corresponding information about the organization's own product from approved published and supplementary documentation, subject to the user's access.
4. Map comparable capabilities and identify differences.
5. Generate a structured battlecard.
6. Attach evidence links for competitor claims and the organization's own product claims.

A battlecard may include:

| Section | What it should contain |
|---|---|
| Competitor capability | Feature or claim found on the competitor page |
| Our product mapping | Relevant corresponding capability, if documented |
| Comparison | Similarity, difference, or an area requiring investigation |
| Evidence | Direct source links for both sides where available |
| Confidence / caveat | Whether the comparison is well-supported or incomplete |
| Sales conversation angle | A neutral question or discussion point—not an unsupported superiority claim |

**Important comparison rule:** If a capability is not found in the reviewed sources, label it “Not found in reviewed sources” or “Needs validation.” Do not claim that a competitor or the organization's product lacks a feature solely because a webpage did not mention it. A generated battlecard is a research aid, not an automatically verified competitive claim.

See [Browser Assistant and Battlecard Workflow](browser-assistant-and-battlecards.md).

## 8. Feedback and continuous improvement

The user experience included a feedback action after an answer, such as thumbs-up or thumbs-down, with an optional comment.

The available workflow/backend artifacts support a feedback intake path that normalizes the rating and message/session context, sends it to the backend, logs feedback to a spreadsheet, and routes negative feedback to an alert path.

The original improvement idea was to calculate feedback percentages and use historical ratings to help prefer more useful answers in future related queries.

**Status distinction:** feedback collection and logging are represented in the reviewed artifacts. Automatically selecting the highest-voted answer as the response to a future question is not established by those artifacts and should be treated as a planned feedback-informed ranking feature unless a separate implementation/demo proves it.

Ratings are quality signals, not factual ground truth. A highly rated answer can still be wrong; source evidence and expert review remain important.

## 9. Competitive intelligence beyond the browser

The browser battlecard is an on-demand, page-context use case. The project also contains a separate recurring competitive-intelligence digest pattern.

The weekly workflow requests a backend digest, formats competitor updates, and can report source-fetch status, newly observed facts, and potential implications. The export includes a place for a previous-facts baseline, but the storage/retrieval and delivery integrations need to be configured before week-over-week tracking can be claimed as operational.

This creates two complementary modes:

- **On-demand battlecard:** compare a competitor page while a user is browsing.
- **Scheduled intelligence digest:** review changes across selected competitor sources over time.

## 10. Why the architecture is split into layers

The project separates responsibilities rather than putting every concern into one large automation:

- **Browser extension:** user interaction and current-page context.
- **n8n:** triggers, schedules, workflow routing, and external integrations.
- **FastAPI:** application APIs and core processing services.
- **RAG layer:** document chunking, embeddings, retrieval, ranking, and grounded context.
- **Vector and keyword indexes:** searchable product knowledge.
- **RFP services:** document parsing and requirement-level analysis.
- **Feedback and competitive services:** supporting quality and research workflows.

This separation is intended to make the system easier to test, debug, and extend. It does not automatically guarantee production reliability, security, or availability.

## 11. Evidence and status language

This portfolio distinguishes four kinds of progress:

- **Implemented in code / workflow:** the reviewed source or workflow export contains the relevant implementation.
- **Tested:** a test or controlled run provides evidence for the stated scope.
- **Experimental:** the approach was explored, but complete implementation or validation is not established.
- **Planned:** the feature is part of the intended direction but is not proven by the reviewed artifacts.

The uploaded project snapshot passed 16 automated tests with 4 warnings during a local review. That is limited test evidence, not proof of live deployment or production readiness.

## 12. Non-goals and safeguards

The assistant is not intended to:

- Replace Product Managers or subject-matter experts.
- Make unsupported claims about product capabilities.
- Treat retrieval failure as proof that a feature does not exist.
- Publish confidential internal documentation or customer RFP content.
- Automatically send unreviewed high-impact claims as customer commitments.
- Treat a feedback percentage as a guarantee of factual correctness.

The public repository uses generic product/vendor language. Real credentials, internal URLs, customer data, proprietary documents, and private screenshots must remain excluded.

## 13. The central idea

The project started as an attempt to answer EPP RFP questions. It evolved into a broader assistant that connects product knowledge, requirement analysis, internal collaboration, feedback, and competitive intelligence.

The unifying idea is simple:

**Make reliable product knowledge easier to find, compare, verify, and use—wherever the internal team is working.**
