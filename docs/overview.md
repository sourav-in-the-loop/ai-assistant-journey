# Project Overview

## Problem being explored

Teams working with technical products repeatedly need to answer questions about capabilities, configuration, deployment, integrations, and customer RFP requirements. When useful information is spread across documentation, answering consistently can take time and may require escalation to subject-matter experts.

This project explores an assistant that combines document-grounded question answering with structured RFP requirement analysis.

## Intended capabilities

- Ingest product documentation and selected web content.
- Split source material into retrievable chunks with metadata.
- Retrieve relevant evidence for a user's question.
- Generate answers that refer back to retrieved sources.
- Parse RFP files into candidate requirements.
- Assess each requirement against available documentation and produce structured findings.
- Expose the assistant through a browser extension and workflow integrations.

These are project goals and implemented components, not a claim that every capability is production-ready.

## Current implementation represented by the uploaded project snapshot

- **API:** FastAPI application with versioned API routes and a health endpoint.
- **Retrieval:** vector search with a BM25 keyword index and Reciprocal Rank Fusion (RRF).
- **Vector storage:** Pinecone integration, with an in-memory development fallback.
- **Embeddings and generation:** provider integrations with offline/degraded paths for local development.
- **RFP processing:** PDF, DOCX, XLSX, and text parsing, followed by per-requirement analysis.
- **Orchestration:** five n8n workflow exports for chat, ingestion, feedback, document freshness, and a weekly competitive-intelligence digest.
- **Browser UI:** extension source is included in the archive.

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

## Public portfolio approach

This repository will focus on sanitized architecture, platform experiments, engineering decisions, test evidence, and synthetic demonstrations. Proprietary source documents, real customer RFPs, credentials, runtime data, and private endpoints will not be committed.
