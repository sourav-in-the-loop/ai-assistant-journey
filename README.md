# AI Assistant Journey

An evolving engineering portfolio documenting the research, experiments, architecture decisions, implementation work, debugging, and lessons behind an AI-powered knowledge and RFP analysis assistant.

> **Project status:** Actively evolving. This repository records both completed work and work in progress; it is not presented as a finished, production-ready product.

## Why this project exists

Product, Sales, and Support teams often need accurate answers about product capabilities, technical requirements, and customer RFPs. When the answer is not readily available, questions can be escalated to Product Managers, slowing down customer responses.

This project explores how an AI assistant can help teams:
- Find relevant information across product documentation and approved web content.
- Answer product questions with source-grounded context.
- Review RFP requirements and organize findings.
- Compare requirements against available product information.
- Surface gaps, uncertainties, and items that need human validation.

## The engineering journey

The work evolved through experiments with multiple approaches and platforms, rather than following a single fixed architecture.

| Area | What is documented here |
|---|---|
| Platform exploration | Copilot Studio, Power Automate, Flowise, and n8n experiments |
| Knowledge ingestion | Document processing, Markdown preparation, chunking, metadata, and indexing |
| Retrieval | Vector search, keyword retrieval, hybrid retrieval, and relevance improvements |
| RFP analysis | Requirement extraction, structured analysis, and report generation |
| Backend | FastAPI-based services and integration experiments |
| Browser experience | Chrome extension concept and implementation |
| Reliability | Debugging notes, fallback handling, testing, and known limitations |

## Repository map

- `docs/` — project overview, architecture, evolution, and lessons learned
- `platforms/` — platform-specific experiments and implementation notes
- `backend/` — backend source and technical notes (to be added after review)
- `extension/` — browser extension source and demo material (to be added after review)
- `assets/` — approved, sanitized screenshots, diagrams, GIFs, and demo media

## Current status

Statuses are intentionally explicit and will be updated as the project evolves.

- **Explored:** multiple low-code and orchestration approaches.
- **Implemented / tested:** selected ingestion, retrieval, backend, and extension components are represented in the project materials and will be documented with evidence.
- **In progress:** consolidating the history, validating artifacts, improving documentation, and preparing sanitized demonstrations.
- **Planned:** curated GIF/video walkthroughs, additional evaluation evidence, and clearer setup instructions.

A feature is not considered complete merely because it appears in a diagram or plan. Where evidence is incomplete, the documentation will say so.

## Demos and visuals

Screenshots and short demonstrations will be added under `assets/`. Secrets, internal URLs, customer information, and confidential product/company details must be removed before publication.

GitHub README previews support animated GIFs. For longer video demonstrations, this repository will use a short preview GIF or thumbnail that links to the full video.

## Documentation

- [Project overview](docs/overview.md)
- [Evolution and platform experiments](docs/evolution.md)
- [Architecture](docs/architecture.md)
- [Lessons learned](docs/lessons-learned.md)
- [RAG engineering deep dive](docs/rag-deep-dive.md)
- [Backend deep dive (52-file RAR review)](docs/backend-deep-dive.md)
- [PDF ingestion and background processing patterns](docs/pdf-ingestion-patterns.md)
- [n8n workflow deep dive](docs/n8n-workflow-deep-dive.md)
- [Modular n8n workflows: maintainability and orchestration](docs/modular-n8n-workflows.md)

The initial overview, evolution, architecture, and lessons-learned pages are now available. More evidence and sanitized demos will be added incrementally.

## Important note

This is a learning and engineering journey portfolio. It may include prototypes, experiments, partial implementations, and planned work. It does not claim that every component is deployed, production-ready, or currently operational.

---
