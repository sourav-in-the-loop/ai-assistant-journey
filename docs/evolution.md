# Platform Evolution

This page records the progression of the project as represented by the available notes and source artifacts. The stages describe experiments and implementation snapshots; they should not be read as a claim that every platform is still active or deployed.

## 1. Copilot Studio and Power Automate — initial exploration

The early prototype explored a low-code approach to document-based assistance.

A documented flow included:
- A file-modified trigger.
- HTTP and file-listing actions.
- A loop over files.
- File-content retrieval and conversion.
- Accumulation of extracted text.
- A prompt execution step.
- An email action.

The artifacts also show a prompt execution failure caused by unavailable capacity/credits. A direct API-based model call was explored as a workaround.

**Learning:** low-code orchestration can connect document events and AI steps quickly, but platform capacity, licensing, and connector behavior can become implementation constraints.

## 2. Flowise — visual RAG experimentation

Flowise was explored as a visual way to assemble retrieval-augmented generation components and test the document-to-chat path.

The available archive does not contain a complete Flowise export. Detailed claims about its exact node graph or measured performance are therefore intentionally omitted here.

**Learning to document further:** capture the actual flow export or screenshots before publishing detailed implementation claims.

## 3. n8n — workflow orchestration

The current archive contains five n8n workflow exports:

| Workflow | Purpose represented in the export |
|---|---|
| Chat webhook | Validate an incoming extension message, call the API, and return the response |
| Document ingestion | Retrieve Markdown files from a cloud folder and send them to the API |
| Feedback | Receive feedback, store it through the API, and route negative feedback to email/Sheets actions |
| Freshness check | Trigger a crawl/re-ingestion check and format a change summary |
| Weekly competitive digest | Trigger a weekly digest endpoint and format the result |

**Implementation caveat:** the freshness and competitive digest exports include sticky-note placeholders for downstream notifications. Those notes are not executable notification nodes.

**Learning:** separating chat, ingestion, feedback, and scheduled maintenance into distinct workflows makes the orchestration responsibilities easier to inspect and evolve.

## 4. FastAPI + n8n — hybrid architecture

The uploaded project snapshot uses FastAPI for application logic and n8n for workflow orchestration.

The API contains services for retrieval, embeddings, vector storage, document crawling/loading, RFP parsing and analysis, feedback, and competitive-intelligence functions. n8n handles external triggers and calls the API through HTTP nodes.

**Learning:** keeping core application logic in a testable backend while using workflow automation for triggers and integrations gives each layer a clearer responsibility.

## What is still needed for a complete historical record

- Original Flowise exports or screenshots.
- Earlier n8n workflow exports, if they differ from the five workflows in this archive.
- Sanitized screenshots showing the platform experiments and debugging process.
- A dated changelog that distinguishes verified dates from approximate recollections.

The portfolio will add these only when the supporting artifacts are available.
