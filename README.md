<!-- Hero banner -->
<p align="center">
  <img src="./assets/hero-banner.svg" alt="AI Assistant Journey — Engineering Portfolio" width="100%"/>
</p>

<p align="center">
  <strong>Research • Build • Debug • Improve</strong><br/>
  An evolving engineering portfolio: from an internal RFP bot to an AI-powered product knowledge, RFP analysis, and competitive intelligence assistant.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Status-Actively%20Evolving-0f766e?style=for-the-badge" alt="Actively evolving"/>
  <img src="https://img.shields.io/badge/Focus-RAG%20%7C%20RFP%20%7C%20Battlecards-2563eb?style=for-the-badge" alt="RAG, RFP, battlecards"/>
  <img src="https://img.shields.io/badge/Portfolio-Engineering%20Journey-475569?style=for-the-badge" alt="Engineering journey"/>
</p>

> **Project status:** This repository documents research, experiments, implementation snapshots, debugging decisions, and work in progress. It is intentionally not presented as a finished, production-ready product.

## The idea in 60 seconds

The project started with a simple problem: customer-facing teams often need Product Managers or subject-matter experts to answer product questions and validate RFP requirements. Useful information exists, but it is spread across published documentation, internal references, and individual team knowledge.

The goal grew into an internal assistant that helps teams **find, compare, verify, and use product knowledge**—with evidence and human review where needed.

## Suggested reading path

For a focused portfolio review, follow this sequence:

1. [Project overview](docs/overview.md) — the problem, users, and product direction.
2. [Architecture](docs/architecture.md) and [RAG deep dive](docs/rag-deep-dive.md) — the system boundaries and retrieval design.
3. [Workflow index](docs/workflows/README.md) — how ingestion, chat, RFP, and feedback were orchestrated.
4. [End-to-end RAG trace](examples/rag-end-to-end-walkthrough.md) — a reproducible synthetic retrieval and evidence walkthrough.
5. [RFP traceability report](examples/rfp-traceability-report.md) — requirement-level evidence, verdicts, and review actions.
   - [RFP file-format validation matrix](examples/rfp-validation/validation-matrix.md) — PDF/DOCX/XLSX edge cases and Excel output checks.
6. [Browser page-context walkthrough](examples/browser-page-context-battlecard-walkthrough.md) — the extension trust boundary and battlecard process.
7. [Engineering challenges](docs/engineering-challenges-and-solutions.md) and [testing/security readiness](docs/testing-evaluation-and-security.md) — what was learned, validated, and left open.
   - [Browser E2E plan](examples/browser-e2e/README.md) and [security validation checklist](docs/security-validation-checklist.md).
8. [Five-minute portfolio demo script](docs/portfolio-demo-script.md) — a recruiter-friendly walkthrough with honest evidence boundaries.

The [live RAG evaluation harness](examples/evaluation/live-rag-eval.py) includes configurable endpoint/auth settings, a six-question smoke set, and a JSON result report. Its metric boundaries and setup instructions are documented in [Validation, Testing & Security Readiness](docs/testing-evaluation-and-security.md). The repository CI checks local Markdown links, runs synthetic fixture integrity tests and a deterministic RAG trace, and parses/renders all fenced Mermaid diagrams using Mermaid CLI. Run `python scripts/validate_markdown_links.py` locally to check relative Markdown links and image paths.

## Product journey

<p align="center">
  <img src="https://raw.githubusercontent.com/GTASOUL/ai-assistant-journey/main/assets/product-journey-map.svg" alt="Product journey from internal coordination problem to two-source knowledge, RAG, RFP analysis, browser assistant and battlecards" width="100%"/>
</p>

### Four connected capabilities

| Capability | What it is intended to do |
|---|---|
| **Product Knowledge Assistant** | Answer internal product questions using published website content and approved supplementary documentation, with source references. |
| **RFP Analysis** | Extract requirements from customer RFPs and assess them as Present, Partial, Absent, or Unclear against available product evidence. |
| **Browser Assistant** | Provide a draggable floating assistant that can use relevant context from the webpage currently being viewed. |
| **Competitive Battlecards** | On a competitor product page, map competitor claims against our product's documented capabilities and produce a source-linked comparison for human review. |

A separate competitive-intelligence workflow also explores recurring competitor updates and weekly digests.

The supplied four-tab workbench prototype also explores **Feature Mapping, Battlecards, Documentation Review, and an RFP Helper**. See the [Competitive Intelligence & RFP Workbench review](docs/competitive-intelligence-workbench.md) for its UX, proposed data model, integration architecture, front-end security review, and implementation boundaries. The supplied static claims are treated as unverified until source-checked.

## How the browser battlecard is intended to work

<p align="center">
  <img src="https://raw.githubusercontent.com/GTASOUL/ai-assistant-journey/main/assets/browser-battlecard-flow.svg" alt="Browser extension battlecard workflow: competitor page context, product evidence retrieval, structured comparison and human review" width="100%"/>
</p>

The extension is intended to make competitive research contextual: open the floating assistant on a competitor's website, extract relevant page claims, retrieve corresponding evidence about our product, and generate a battlecard with source links on both sides.

**Evidence matters:** “Not found in reviewed sources” must not be treated as proof that a feature does not exist. Comparisons need caveats and human validation before external use.

## Product demonstration

<p align="center">
  <img src="https://raw.githubusercontent.com/GTASOUL/ai-assistant-journey/main/assets/demo-walkthrough.svg" alt="Four-stage demo: product question, RFP analysis, browser battlecard, and feedback loop" width="100%"/>
</p>

Explore the [synthetic end-to-end demo walkthrough](docs/demo-and-feature-walkthrough.md), including sample product Q&A, RFP requirement assessments, competitor battlecards, feedback, and a live-demo script. All sample names and outputs are fictional and clearly labelled.

The [requirement-level RFP traceability report](examples/rfp-traceability-report.md) and [browser page-context battlecard walkthrough](examples/browser-page-context-battlecard-walkthrough.md) provide detailed, fictional evidence records and review steps. For a step-by-step retrieval trace, see the [End-to-End RAG Walkthrough](examples/rag-end-to-end-walkthrough.md), including a runnable RRF trace fixture and an explicit unsupported-evidence case. For hands-on, inspectable fixtures, start with the [Synthetic Demo Lab](examples/README.md): a fictional product knowledge base, a requirement-by-requirement [RFP assessment](examples/synthetic-rfp-analysis-walkthrough.md), a source-aware competitive battlecard, and [retrieval smoke tests](examples/evaluation/synthetic-product-knowledge-smoke-tests.json).

## Selected implementation screenshots

A curated set of reviewed development captures is available in the [Screenshot Gallery](docs/screenshot-gallery.md). It includes workflow-editor views, the floating browser assistant UI, historical ingestion-run evidence, and RFP pipeline context. Competitive battlecards are represented by an architecture diagram and a clearly fictional example—not by a claimed live battlecard screenshot—because the closest historical response capture contains customer-specific context.

<p align="center">
  <img src="./assets/screenshots/Screenshot%202026-07-10%20155615.png" alt="Floating browser assistant interface" width="48%"/>
  <img src="./assets/screenshots/Screenshot%202026-07-10%20110326.png" alt="Feedback workflow with positive and review branches" width="48%"/>
</p>

## Architecture snapshot

Explore the [detailed workflow blueprints](docs/workflow-blueprints.md) for the hybrid RAG pipeline and the [sanitized n8n technical design](docs/n8n-workflow-technical-design.md), based on the supplied 57-node workflow TDD.

<p align="center">
  <img src="./assets/n8n-five-subflows.svg" alt="Five logical sub-flows inside the documented 57-node n8n assistant workflow" width="100%"/>
</p>

The technical design breaks down OneDrive ingestion, Firecrawl website ingestion, chat Q&A, RFP extraction, and feedback capture—including model connections, vector-store behaviour, known security issues, and a remediation backlog.

### Detailed n8n workflow walkthroughs

The five logical sub-flows are now documented individually, with Mermaid diagrams, node responsibilities, data hand-offs, failure modes, validation plans, and security boundaries. Start with the [workflow index](docs/workflows/README.md):

- [01 — OneDrive Markdown ingestion](docs/workflows/01-onedrive-markdown-ingestion.md)
- [02 — Firecrawl website ingestion](docs/workflows/02-firecrawl-website-ingestion.md)
- [03 — Chat, intent routing & RAG](docs/workflows/03-chat-rag-routing.md)
- [04 — RFP document extraction](docs/workflows/04-rfp-document-analysis.md)
- [05 — Feedback and review loop](docs/workflows/05-feedback-review-loop.md)

These walkthroughs cover the nodes identified in the supplied TDD; they are not represented as an exhaustive 57-node inventory.

### Reusable n8n engineering patterns

I also reviewed selected community workflow templates and mapped useful techniques to this assistant—idempotent vector re-ingestion, metadata-backed citations, session isolation, bounded retries, webhook authentication, deterministic QA gates and human approval. See the [n8n template pattern research](docs/n8n-template-pattern-research.md) for source links, adoption decisions and implementation caveats. These are recommendations until implemented and tested in the actual workflows.

For the concrete next-step plan—proposed n8n node chains, payload contracts, Code-node examples, retry rules, security boundaries, citation validation, RFP QA gates, and a test matrix—see the [Technical Upgrade Blueprint](docs/technical-upgrade-blueprint.md). It is a proposed implementation plan, not a claim that these changes are already live.


<p align="center">
  <img src="https://raw.githubusercontent.com/GTASOUL/ai-assistant-journey/main/assets/system-overview.svg" alt="High-level architecture: knowledge sources, n8n orchestration, FastAPI services, retrieval and generation, RFP analysis, and browser assistant" width="100%"/>
</p>

The knowledge foundation combines two source families:

1. **Published product website:** selected documentation pages crawled, extracted, and indexed with source URLs.
2. **Internal supplementary references:** approved Markdown documentation and whitepapers ingested from managed cloud storage, with source metadata.

The reviewed backend snapshot includes hybrid retrieval using dense vector search and BM25 keyword search, combined with Reciprocal Rank Fusion (RRF). The architecture and RAG documents explain the implementation and its limitations.

## The engineering journey

The project evolved through successive platform experiments, each shaped by practical constraints:

| Stage | What was explored | Why the approach evolved |
|---|---|---|
| Initial Microsoft Copilot experiment | A basic product / EPP RFP bot using an Office-account offering | Access, customization, and reliability constraints |
| Copilot Studio | Custom knowledge sources, instructions, agent behaviour, model options, and external-model exploration | Paid licensing / usage constraints |
| Power Automate | Document-oriented flows and AI-assisted automation | Prototype progress, but source-count and licensing limits |
| Flowise | Visual RAG workflow exploration and platform research | Compared extensibility and open-source options |
| n8n | Modular workflow orchestration for ingestion, chat, feedback, freshness, and competitive research | Greater workflow control and extensibility; security concerns motivated a more controlled self-hosted/backend direction |
| FastAPI + RAG backend | Dedicated APIs and core retrieval, RFP, ingestion, feedback, and competitive services | Separate orchestration from application logic |

See [Platform Evolution](docs/evolution.md) for the detailed progression and [Product Vision & User Journeys](docs/product-vision-and-user-journeys.md) for the problem, teams, and end-to-end workflows.

## Engineering areas documented

- **Knowledge ingestion:** website crawling, Markdown preparation, chunking, metadata, and indexing.
- **Retrieval engineering:** vector search, BM25, hybrid retrieval, RRF, relevance tuning, and grounding.
- **RFP analysis:** PDF/DOCX/XLSX/text parsing, requirement-level assessment, evidence, and uncertainty.
- **Workflow orchestration:** modular n8n workflows with independent triggers and FastAPI service boundaries.
- **Backend:** FastAPI routes, provider integrations, vector-store fallback, and supporting services.
- **Browser experience:** page-context assistant and competitive battlecard workflow.
- **Quality and reliability:** feedback collection, testing, fallback handling, debugging, and known limitations.

## Explore the repository

<details open>
<summary><strong>Product and experience</strong></summary>

- [Product vision and user journeys](docs/product-vision-and-user-journeys.md)
- [Browser assistant and competitive battlecards](docs/browser-assistant-and-battlecards.md)
- [Product demonstration & feature walkthrough](docs/demo-and-feature-walkthrough.md)
- [Five-minute portfolio demo script](docs/portfolio-demo-script.md)
- [Project overview](docs/overview.md)

</details>

<details>
<summary><strong>Engineering deep dives</strong></summary>

- [Platform evolution](docs/evolution.md)
- [Platform research & technology selection](docs/platform-research-and-selection.md)
- [Workflow blueprints: n8n, FastAPI & hybrid RAG](docs/workflow-blueprints.md)
- [n8n Technical Design — five sub-flows and 57-node snapshot](docs/n8n-workflow-technical-design.md)
- [RFP Analysis Engine — Technical Deep Dive](docs/rfp-analysis-engine.md)
- [Browser Assistant & Battlecards — Engineering Walkthrough](docs/browser-assistant-engineering.md)
- [Testing, Evaluation & Security Readiness](docs/testing-evaluation-and-security.md)
- [Architecture](docs/architecture.md)
- [Engineering challenges & solutions](docs/engineering-challenges-and-solutions.md)
- [Case study: embedding and vector-index compatibility](docs/engineering-case-study-embedding-compatibility.md)
- [Results, impact & learnings](docs/results-impact-and-learnings.md)
- [Product roadmap & engineering ideas](docs/roadmap-and-ideas.md)
- [RAG engineering deep dive](docs/rag-deep-dive.md)
- [Backend deep dive](docs/backend-deep-dive.md)
- [PDF ingestion and background processing patterns](docs/pdf-ingestion-patterns.md)
- [Modular n8n workflows](docs/modular-n8n-workflows.md)
- [Lessons learned](docs/lessons-learned.md)

</details>

## Current evidence and status

- **Source-reviewed:** FastAPI backend, retrieval services, RFP parsing/analysis, and five n8n workflow exports were present in the reviewed project snapshot.
- **Workflow-defined:** document ingestion, chat, feedback, documentation freshness, and weekly competitive digest paths are represented in n8n exports.
- **Browser source present:** extension source folders were included in the reviewed archive; full battlecard behaviour still needs end-to-end validation.
- **Locally tested:** one reviewed backend archive snapshot passed **16 tests**, with **4 warnings**. This is separate from the portfolio fixture CI run.
- **Portfolio fixture CI:** GitHub Actions passed **10 synthetic fixture-integrity tests**, including SVG XML and key local-link checks, and executed the deterministic RAG trace successfully ([latest run details](https://github.com/GTASOUL/ai-assistant-journey/actions/runs/47347417927)). These checks do not call the live model, Pinecone, FastAPI, n8n, or browser extension.
- **Demo evidence:** source-linked synthetic RAG, requirement-level RFP, and browser page-context walkthroughs are now indexed under [Synthetic Demo Lab](examples/README.md).
- **Still requiring external validation:** live retrieval/model evaluation, real RFP extraction/report tests, browser end-to-end tests, and deployment/security testing.

A diagram or prompt is not proof of a working feature. The documentation distinguishes implementation evidence from experiments, placeholders, and planned behaviour.

## Repository structure

```text
ai-assistant-journey/
├── assets/       # Architecture, workflow and product journey visuals
├── docs/         # Product, architecture, RAG, RFP, backend and lessons
└── examples/     # Fictional, reusable demo fixtures and walkthroughs
    ├── README.md
    ├── rag-end-to-end-walkthrough.md
    ├── rfp-traceability-report.md / .json
    ├── browser-page-context-battlecard-walkthrough.md
    └── evaluation/ # RAG trace fixtures and automated integrity tests
```

The public repository currently emphasizes documented engineering decisions and safe, synthetic examples. Private implementation files are not implied to be present in this tree.

## Security and publication boundary

The public portfolio intentionally uses generic product/vendor language. Do not publish raw workflow exports, environment files, API keys, webhook IDs, private URLs, internal product documentation, customer RFPs, reports, tenant identifiers, or identifiable screenshots. Any demo should use synthetic or explicitly approved content.

## Important note

This is an engineering journey portfolio—not a claim that every component is deployed, production-ready, or currently operational. Its purpose is to show the problem-solving process, architectural reasoning, implementation work, trade-offs, and lessons learned.

---

<p align="center"><sub>Built iteratively — with an emphasis on evidence, maintainability, and honest engineering documentation.</sub></p>
