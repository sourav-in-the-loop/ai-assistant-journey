# Project Overview

## What this project is

An evolving AI-assisted product knowledge, RFP analysis, and competitive intelligence workspace. It began as a focused product/EPP RFP bot and grew into a broader internal assistant for Support, Product, Sales, Presales, and Vendor Management workflows.

The goal is to make product knowledge easier to find, compare, verify, and use—while reducing repetitive research and avoidable internal escalations.

For the complete product story, see [Product Vision and User Journeys](product-vision-and-user-journeys.md).

## The problem

Teams working with technical products repeatedly need answers about capabilities, configuration, deployment, integrations, and customer security requirements. Information can be spread across published documentation, internal supplementary material, and subject-matter experts.

A support query may move from Support to a Product Manager before a customer can receive a reliable response. RFP work adds another layer: individual customer requirements must be extracted, mapped to product evidence, and reviewed before a bid response is prepared.

The assistant is intended to reduce the manual information-gathering and coordination involved in these tasks—not to replace expert approval or make unsupported product commitments.

## Four connected capability areas

<p align="center">
  <img src="../assets/capabilities-grid.svg" alt="Four connected capabilities: product knowledge assistant, RFP analysis, browser assistant, and competitive battlecards, with evidence-based status labels" width="100%"/>
</p>


1. **Product Knowledge Assistant:** answer internal questions using retrieved product documentation and source references.
2. **RFP Analysis:** parse customer documents, identify individual requirements, and assess evidence as Present, Partial, Absent, or Unclear.
3. **Browser Assistant:** provide a floating, draggable interface that can use relevant context from the current webpage.
4. **Competitive Battlecards:** when browsing a competitor product page, compare its documented claims with our product's approved evidence and produce a source-linked battlecard for human review.

A separate weekly competitive-intelligence workflow explores recurring updates across selected competitor sources.

## Knowledge foundation: two source families

- **Published website documentation:** selected product pages are crawled or fetched, converted into clean text/Markdown, tagged with source URLs, and indexed.
- **Internal supplementary documentation:** approved Markdown documents and whitepapers are stored in a managed cloud folder, ingested with filename and source metadata, and indexed alongside the published content.

The sources remain distinguishable through metadata. Internal documents may have access restrictions and must not be exposed to users who are not authorized to see them.

## High-level user journeys

### Product question

Question → retrieve relevant evidence → generate a grounded answer → attach sources and uncertainty → internal review → customer-facing team prepares the response → feedback is collected.

Product Manager review is intended when the question is ambiguous, high impact, unsupported by published information, or likely to create a customer commitment. It is not necessarily mandatory for every answer.

### RFP analysis

RFP file → parse supported formats → identify requirements → retrieve product evidence → classify each requirement → produce structured findings → human validation.

An absent retrieval result is not automatically proof that a product lacks a capability.

### Competitor battlecard

Competitor webpage → extract page claims → retrieve our product evidence → map comparable capabilities → generate a structured battlecard with source links and caveats → human review.

See [Browser Assistant and Battlecards](browser-assistant-and-battlecards.md) for the detailed flow and status boundaries.

## Current implementation represented by the uploaded project snapshot

- **API:** FastAPI application with versioned API routes and a health endpoint.
- **Retrieval:** vector search with a BM25 keyword index and Reciprocal Rank Fusion (RRF).
- **Vector storage:** Pinecone integration, with an in-memory development fallback.
- **Embeddings and generation:** provider integrations with offline/degraded paths for local development.
- **RFP processing:** PDF, DOCX, XLSX, and text parsing, followed by per-requirement analysis.
- **Orchestration:** five n8n workflow exports for chat, ingestion, feedback, document freshness, and a weekly competitive-intelligence digest.
- **Browser UI:** extension source folders are included in the reviewed archive; full battlecard behaviour is not established by source presence alone.

## Feedback and quality signals

The reviewed workflow/backend artifacts include feedback intake, rating/comment normalization, API persistence, spreadsheet logging, and a negative-feedback alert path.

The broader idea was to calculate feedback percentages and eventually use feedback to inform answer ranking. Automatic reuse of the highest-voted answer in future retrieval is not established by the reviewed snapshot and remains a separate feature to validate.

## Validation snapshot

The uploaded source archive was extracted and its Python test suite was run in an isolated temporary directory during the portfolio review.

- **Result:** 16 tests passed.
- **Warnings:** the run emitted deprecation warnings, including FastAPI startup-event usage and a UTC datetime call.
- **Scope:** this is a local test-suite result, not a deployment, load, security, or end-to-end integration certification.

## Important limitations

- The archive contains environment and data files that are not suitable for public publication.
- The included knowledge-base documents contain vendor/product-specific material and should not be republished without authorization.
- Generated RFP reports include identifiable customer/project references and must remain private or be replaced with synthetic examples.
- Some n8n notification steps are sticky-note placeholders rather than executable integrations.
- External API integrations require separately configured credentials; offline fallbacks do not represent equivalent model quality.
- Competitor/RFP intent routing and complete battlecard accuracy require end-to-end validation.
- A browser page's failure to mention a feature must not be interpreted as proof that the feature is absent.

## Public portfolio approach

This repository focuses on sanitized architecture, platform experiments, engineering decisions, test evidence, and synthetic demonstrations. Proprietary source documents, real customer RFPs, credentials, runtime data, and private endpoints must not be committed.
