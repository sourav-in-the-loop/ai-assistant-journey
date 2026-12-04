<!-- Hero banner -->
<p align="center">
  <img src="assets/hero-banner.svg" alt="AI Assistant Journey — Engineering Portfolio" width="100%" />
</p>

<p align="center">
  <strong>Research • Build • Debug • Improve</strong><br/>
  An evolving engineering portfolio on building an AI-powered knowledge and RFP analysis assistant.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Status-Actively%20Evolving-0f766e?style=for-the-badge" alt="Actively evolving"/>
  <img src="https://img.shields.io/badge/Focus-RAG%20%7C%20RFP%20%7C%20Automation-2563eb?style=for-the-badge" alt="RAG, RFP, Automation"/>
  <img src="https://img.shields.io/badge/Portfolio-Engineering%20Journey-475569?style=for-the-badge" alt="Engineering journey"/>
</p>

> **Project status:** This repository records research, experiments, implemented components, debugging, and work in progress. It is intentionally not presented as a finished, production-ready product.

## At a glance

The project explores how Product, Sales, and Support teams can find reliable answers about product capabilities and technical requirements, while reducing avoidable escalations to Product Managers.

| Knowledge assistant | RFP analysis |
|---|---|
| Retrieve information from documentation and approved web content | Extract and organize requirements from RFP files |
| Ground responses in relevant context | Assess evidence as Present / Partial / Absent / Unclear |
| Surface uncertainty and documentation gaps | Highlight areas requiring human validation |

## Architecture snapshot

<p align="center">
  <img src="assets/system-overview.svg" alt="High-level architecture: knowledge sources, n8n orchestration, FastAPI services, retrieval and generation, RFP analysis, and browser assistant" width="100%"/>
</p>

*Conceptual overview. The detailed documentation distinguishes implemented components from experiments, placeholders, and planned integrations.*

## The engineering journey

The work evolved through multiple approaches rather than following one fixed architecture.

| Area | What this portfolio covers |
|---|---|
| Platform exploration | Copilot Studio, Power Automate, Flowise, and n8n experiments |
| Knowledge ingestion | Document processing, Markdown preparation, chunking, metadata, and indexing |
| Retrieval engineering | Vector search, keyword retrieval, hybrid retrieval, and relevance improvements |
| RFP analysis | Requirement extraction, structured analysis, evidence, and report generation |
| Backend | FastAPI services, API boundaries, and integration experiments |
| Browser experience | Browser extension concept and implementation |
| Reliability | Debugging, fallback handling, testing, and known limitations |

## Explore the repository

<details open>
<summary><strong>Technical documentation</strong></summary>

- [Project overview](docs/overview.md)
- [Evolution and platform experiments](docs/evolution.md)
- [Architecture](docs/architecture.md)
- [RAG engineering deep dive](docs/rag-deep-dive.md)
- [Backend deep dive](docs/backend-deep-dive.md)
- [PDF ingestion and background processing patterns](docs/pdf-ingestion-patterns.md)
- [Modular n8n workflows: maintainability and orchestration](docs/modular-n8n-workflows.md)
- [Lessons learned](docs/lessons-learned.md)

</details>

## Current progress

- **Explored:** multiple low-code and orchestration approaches.
- **Implemented / tested:** selected ingestion, retrieval, backend, and extension components are represented in the project materials and will be documented with evidence.
- **In progress:** consolidating the history, validating artifacts, improving documentation, and preparing sanitized demonstrations.
- **Planned:** curated GIF/video walkthroughs, additional evaluation evidence, and clearer setup instructions.

A feature is not considered complete merely because it appears in a diagram or plan. Where evidence is incomplete, the documentation says so.

## Repository structure

```text
ai-assistant-journey/
├── docs/          # Architecture, RAG, backend, workflow and lessons
├── platforms/     # Platform-specific experiments (being documented)
├── backend/       # Reviewed backend source (to be added after sanitization)
├── extension/     # Browser extension source (to be added after review)
└── assets/        # Banners, diagrams, screenshots and demo media
```

## Demos and visuals

Sanitized screenshots, animated GIFs, and short walkthroughs will be added under `assets/`. For longer videos, the README will use a preview image or GIF linking to the full recording.

Before publishing any demo, remove secrets, internal URLs, tenant identifiers, customer information, and confidential product/company details.

## Important note

This is a learning and engineering journey portfolio. It includes a mix of research, prototypes, partial implementations, and planned work. It does not claim that every component is deployed, production-ready, or currently operational.

---

<p align="center"><sub>Built iteratively — with an emphasis on evidence, maintainability, and honest engineering documentation.</sub></p>
