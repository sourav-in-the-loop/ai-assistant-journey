# Platform Evolution

This page records how the project evolved from a basic product/EPP RFP bot into a broader product knowledge and competitive intelligence assistant. The sequence combines the user's project history with the artifacts available in the reviewed source snapshot. Platform experiments should not be read as a claim that every tool remains active or deployed.

## 1. Initial Microsoft Copilot experiment — validating the basic idea

The first attempt was a simple product/EPP RFP bot using the Microsoft Copilot offering available through an Office account.

The purpose was to test whether an assistant could answer basic product questions and help with RFP-related information.

**Why this approach was left behind:** the available access, customization, and reliability were not sufficient for the intended broader use case.

**Learning:** validate the user problem first, but do not assume that a basic chat interface provides the source control, workflow flexibility, and predictable behaviour needed for an internal product assistant.

## 2. Copilot Studio — exploring a more configurable agent

The next exploration was Copilot Studio, also within Microsoft's ecosystem. It offered a more configurable agent-building environment.

The user explored areas such as:

- Configuring knowledge sources.
- Defining instructions and agent behaviour.
- Controlling which information sources and instructions should guide an answer.
- Exploring model choices and the possibility of using an external model through an integration path, including Hugging Face.

**Why this approach was left behind:** paid licensing / usage requirements made it unsuitable for continuing the prototype in the intended way.

**Learning:** customization is valuable, but the total cost and licensing model need to be considered early.

## 3. Power Automate — workflow-based prototype

The project then moved toward Power Automate. This stage went beyond a basic chat experience and explored document-oriented automation.

The user's historical description includes a prototype with flows and connected actions. Available notes describe a path involving file triggers/listing, loops, file-content retrieval and conversion, text accumulation, prompt execution, and an email action.

The user reports that the prototype got close to working, but the source-count limitation became a blocker: using more than roughly ten source links required a paid offering in the configuration they were evaluating.

The available artifacts also record a prompt-capacity / credits failure and an explored direct API-based model-call workaround.

**Learning:** workflow automation can connect business processes quickly, but knowledge-source limits, connector licensing, and AI action capacity can constrain a multi-source knowledge assistant.

## 4. Flowise — visual RAG and platform research

Flowise was explored as a visual way to assemble retrieval-augmented generation components and understand how document ingestion, retrieval, and chat could fit together.

This stage also prompted broader research into which workflow platform was growing, open-source, extensible, and suitable for longer-term development.

The available archive does not contain a complete Flowise export, so detailed claims about its exact node graph or measured performance are intentionally omitted.

**Learning:** compare platforms against openness, security posture, extensibility, maintainability, and operational control—not only how quickly a demo can be assembled.

## 5. n8n — modular workflow orchestration

n8n became the main workflow-orchestration environment in the later implementation.

The project used workflow automation for multiple responsibilities rather than one monolithic flow:

| Workflow | Purpose represented in the reviewed exports |
|---|---|
| Chat webhook | Validate an incoming assistant message, call the API, and return a response |
| Document ingestion | Retrieve Markdown files from managed cloud storage and submit them to the API |
| Feedback | Receive ratings/comments, persist feedback, and route negative feedback to alerting / spreadsheet logging |
| Freshness check | Trigger a documentation crawl/re-ingestion check and format a change summary |
| Weekly competitive digest | Trigger a weekly competitor update request and format the result |

The user's design rationale was longevity: independent workflows make responsibilities easier to understand, modify, test, and extend without unnecessarily changing unrelated paths.

The user also raised security concerns around operating the automation platform. That motivated a more controlled, Docker-based and backend-oriented direction. Docker provides deployment and isolation controls, but it does not by itself remove vulnerabilities; authentication, network exposure, updates, secrets, and configuration still need review.

**Implementation caveat:** the freshness and competitive digest exports include sticky-note placeholders for downstream notifications. Those notes are not executable notification nodes.

## 6. FastAPI + n8n — separating orchestration from application logic

As the requirements expanded, a dedicated FastAPI backend was used alongside n8n.

The division of responsibility became:

- **n8n:** schedules, triggers, workflow routing, and external integration orchestration.
- **FastAPI:** API contracts and core services for ingestion, retrieval, chat, RFP parsing/analysis, feedback, crawling, and competitive intelligence.
- **RAG services:** chunking, embedding generation, vector search, keyword search, ranking, and grounded context.
- **Browser extension:** user interaction and current-page context.

This keeps core application behaviour in a backend that can be tested independently while workflows remain focused on orchestration.

## 7. Why the final scope expanded beyond an RFP bot

The original RFP problem exposed a broader shared need: internal teams needed a reliable way to access product knowledge and compare it against customer and competitor information.

The resulting product direction connected:

1. Product question answering with source references.
2. Requirement-level RFP analysis.
3. Optional Product Manager / subject-matter review.
4. Feedback collection and quality monitoring.
5. Browser-based contextual assistance.
6. Competitor webpage analysis and source-linked battlecards.
7. Scheduled competitive-intelligence updates.

The browser battlecard use case is described in [Browser Assistant and Battlecards](browser-assistant-and-battlecards.md).

## What is still needed for a complete historical record

- Original screenshots or exports for the initial Copilot and Copilot Studio experiments.
- Power Automate screenshots / flow exports that show the prototype and source limitation.
- Original Flowise exports or screenshots.
- Sanitized screenshots showing the n8n workflow evolution and Docker/backend setup.
- A dated changelog that distinguishes verified dates from approximate recollections.

Historical screenshots should be added only after checking for tenant identifiers, internal product names, credentials, customer information, and private URLs.
