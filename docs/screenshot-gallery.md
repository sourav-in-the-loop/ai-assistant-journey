# Screenshot Gallery

This gallery curates selected, genuine project captures from the development timeline. The original timestamped files are retained in `assets/screenshots/`; this page only selects examples that help explain the engineering work.

> **Evidence note:** Screenshots are point-in-time observations. Workflow-editor images show configuration, terminal images show one local run, and UI images show the captured interface state. They do not independently establish current deployment, production readiness, benchmark performance, or end-to-end correctness. Historical run counts are not performance claims.

## Workflow orchestration

### Chat, intent routing and RAG

![n8n chat workflow editor](../assets/screenshots/Screenshot%202026-07-10%20155520.png)

The editor capture shows the main orchestration shape: greeting handling, intent preparation, an agent path, retrieval and response handling. The detailed node-level explanation and known routing/session limitations are documented in [Chat, Intent Routing & RAG](workflows/03-chat-rag-routing.md).

### Feedback and review loop

![n8n feedback workflow](../assets/screenshots/Screenshot%202026-07-10%20110326.png)

The workflow separates the positive-feedback path from the negative-feedback review path. The design risk—promoting positive feedback into the same knowledge index—is discussed in [Feedback and Review Loop](workflows/05-feedback-review-loop.md).

## Browser experience

### Floating assistant

![Floating browser assistant UI](../assets/screenshots/Screenshot%202026-07-10%20155615.png)

This capture shows the floating assistant panel and contextual interaction affordances. It is evidence of the UI state; it does not prove that every page-context or battlecard scenario has passed end-to-end validation. See [Browser Assistant & Battlecards](browser-assistant-and-battlecards.md).

## Ingestion execution evidence

### Supplementary Markdown ingestion

![Supplementary Markdown ingestion terminal output](../assets/screenshots/Screenshot%202026-07-11%20114153.png)

The terminal capture reports one local run's section/chunk counts and table-preservation count. These figures should be treated as historical execution output, not a measured quality benchmark.

### Published documentation crawl

![Website crawl terminal output](../assets/screenshots/Screenshot%202026-07-11%20122450.png)

The terminal capture reports a crawl of 162 pages, zero reported errors and 1,876 ingested chunks in that run. It does not establish that all pages were relevant, deduplicated or correctly indexed.

## RFP analysis

### Requirement-batch processing architecture

![RFP analysis pipeline diagram](../assets/rfp-analysis-engine-flow.svg)

The RFP pipeline is documented as a file-intake, extraction, normalization, retrieval, assessment and reporting flow. The reviewed development captures include a chat-panel upload acknowledgement for a 90-requirement spreadsheet, processed in batches of 10. That capture is not embedded here because the uploaded filename is visible and should be redacted before public presentation. The acknowledgement demonstrates intake and batch-progress messaging only; it is not evidence that all nine batches completed or that the generated analysis was validated. See [RFP Analysis Engine](rfp-analysis-engine.md) and [RFP Document Analysis Workflow](workflows/04-rfp-document-analysis.md).

## Competitive intelligence and battlecards

### Browser-to-battlecard architecture

![Browser battlecard engine flow](../assets/browser-battlecard-engine-flow.svg)

This diagram documents the intended evidence path: treat competitor-page text as untrusted input, extract claims, retrieve our product evidence, compare like-for-like scope, preserve source provenance, and route the draft for human review.

**Capture availability:** the timestamped screenshots reviewed for this section do not provide a clean, public-safe capture of a completed competitor battlecard. One assistant-response capture contains customer-specific commercial context, while other captures are unrelated product troubleshooting or profile material. They are intentionally not embedded as competitive proof. Use the [synthetic battlecard example](../examples/competitor-battlecard-example.md) to inspect the proposed output structure; it is explicitly fictional and is not a live extension result.

### Four-module workbench prototype

The [Competitive Intelligence & RFP Workbench review](competitive-intelligence-workbench.md) documents the supplied front-end prototype: feature mapping, battlecards, documentation review, and RFP helper. The prototype source was reviewed, but it is not evidence that all four modules are connected to live retrieval or validated product data. No screenshot is presented here as a production-ready workbench.

## Local backend check

![Local API health response](../assets/screenshots/Screenshot%202026-07-14%20180434.png)

A local health endpoint response captured during development. This is not a hosted service URL or a claim of ongoing availability.

## Screenshot selection and privacy

The repository contains additional historical screenshots that are intentionally not embedded here. Some are debugging captures, duplicate states, screenshots with private/internal context, or images that are not appropriate for a public portfolio. Keep credentials, webhook URLs, customer names, internal documents, personal information and confidential product material out of public screenshots. The gallery should be expanded only after each image is reviewed for context and disclosure risk.
