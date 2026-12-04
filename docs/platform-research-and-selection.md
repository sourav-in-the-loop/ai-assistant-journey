# Platform Research & Technology Selection

> This chapter documents the reasoning behind the platform choices made during the project. It is a record of a practical prototype journey—not a claim that every platform was benchmarked under identical conditions or that the selected stack is universally best.

## Why platform selection mattered

The original goal was to reduce the repeated coordination between customer-facing teams, Support, and Product Managers when answering product questions or reviewing customer RFPs.

A useful solution needed more than a chat window. It needed to:

- Work with multiple knowledge sources, including published documentation and approved internal references.
- Keep answers connected to evidence and source URLs.
- Support document ingestion and refresh workflows.
- Handle structured RFP requirements, not just conversational questions.
- Allow feedback and human review when the evidence was incomplete.
- Leave room for a browser assistant and competitor battlecards.
- Be maintainable as the scope grew.

The platform decision therefore had to consider both the speed of the first prototype and the control required for a longer-lived system.

## Evaluation criteria

These were the practical questions behind the exploration:

| Criterion | Why it mattered |
|---|---|
| Knowledge-source flexibility | Could the assistant use website content and supplementary files together? |
| Retrieval and grounding | Could answers be tied to relevant passages and source references? |
| Workflow flexibility | Could ingestion, feedback, refresh, and scheduled tasks be orchestrated? |
| Extensibility | Could custom APIs, models, and browser-facing features be added? |
| Cost and licensing | Could experimentation continue without an unexpected paid-tier blocker? |
| Security and deployment control | Could credentials, network access, updates, and runtime configuration be managed? |
| Maintainability | Could responsibilities be separated instead of growing into one difficult-to-debug flow? |
| Testability | Could core logic be tested independently from workflow automation? |

These criteria were more important than choosing a tool simply because it was popular or had the quickest visual setup.

## The exploration, stage by stage

### 1. Microsoft Copilot — test the basic use case

**What was explored**

A basic product / EPP RFP assistant using the Copilot experience available through an Office account.

**What it helped validate**

- A conversational interface could make product information easier to ask for.
- The RFP use case was a practical starting point.
- The problem was not only document storage; the assistant also needed to interpret questions and return useful answers.

**Why the exploration moved on**

The available access and level of control did not appear sufficient for the broader requirements around customization, source handling, and reliability.

**Takeaway**

Start by validating the user problem, but do not confuse a working chat experience with a complete knowledge-assistant architecture.

### 2. Copilot Studio — explore configurable agents

**What was explored**

A more configurable agent-building environment, including:

- Knowledge-source configuration.
- Agent instructions and behaviour.
- Guidance on which sources should inform responses.
- Model options and exploration of an external-model integration path, including Hugging Face.

**What changed the decision**

Paid licensing / usage requirements became a practical constraint for continuing the prototype in the way the project needed.

**Takeaway**

A platform can offer more customization and still be a poor fit if the cost model prevents sustained experimentation or wider use. Licensing needs to be evaluated alongside features.

### 3. Power Automate — move from chat toward workflows

**What was explored**

A workflow-oriented prototype for handling documents and AI-assisted responses. The described flow involved file discovery, looping through files, retrieving content, converting or accumulating text, sending it for model processing, and using an email action.

**What worked as a learning step**

This moved the project closer to a process: files could be collected and passed through a sequence of actions rather than relying only on manually configured chat knowledge.

**Constraints encountered**

- In the configuration being evaluated, the user encountered a source-count limitation at around ten source links, with a paid tier needed to go beyond it.
- Prompt capacity / credits also became a constraint.
- A direct API-based model-call workaround was explored.

These are observations from that particular evaluation and account configuration, not universal limits for every Power Automate plan or connector.

**Takeaway**

Low-code automation can accelerate a prototype, but connector entitlements, AI action limits, and source-count rules can shape the architecture just as much as the workflow designer.

### 4. Flowise — understand visual RAG composition

**What was explored**

Flowise was investigated as a visual environment for connecting retrieval-augmented generation components and understanding how ingestion, retrieval, and chat could work together.

This stage also widened the research question: which platforms offered an open, extensible, and maintainable path for the project?

**Evidence boundary**

The reviewed project archive does not include a complete Flowise workflow export. This chapter therefore records the exploration and learning objective, not a specific Flowise graph, performance result, or completed production integration.

**Takeaway**

Visual RAG builders are useful for learning and prototyping retrieval pipelines. Before adopting one, check how easily custom services, evaluation, security controls, and deployment requirements can be handled.

### 5. n8n — adopt modular workflow orchestration

**Why it became the next direction**

n8n offered a more flexible workflow-orchestration approach for connecting triggers, schedules, APIs, and external services. It also fit the project's move toward independently responsible workflows.

The reviewed exports represent five responsibilities:

| Workflow | Responsibility |
|---|---|
| Chat | Validate an incoming message, call the backend, and return a response |
| Document ingestion | Retrieve Markdown files from managed storage and submit them for ingestion |
| Feedback | Receive ratings/comments, persist feedback, and route negative feedback for attention |
| Documentation freshness | Trigger a crawl / re-ingestion check and format a change summary |
| Weekly competitive digest | Trigger a scheduled competitor update request and format its output |

**Why modularity mattered**

The intention was to avoid putting every responsibility into one large workflow. Separate workflows make it easier to reason about schedules, triggers, integrations, and failure boundaries. They also make future changes less likely to affect unrelated processes.

This is an architectural rationale; the exports alone do not prove that every workflow has been stress-tested or operated reliably over time.

**Security became a design consideration**

During the n8n exploration, security concerns influenced the decision to move toward a more controlled, Docker-based and backend-oriented setup.

Docker can help package and isolate services, but it is not a security guarantee. A secure deployment still requires access control, network restrictions, secret management, patching, backups, and configuration review.

**Implementation caveats**

- The reviewed freshness workflow contains a sticky-note placeholder for downstream notifications, not a configured notification action.
- The competitive digest workflow also contains a sticky-note placeholder for delivery integrations.
- The feedback workflow's parallel branches and webhook response behaviour need further runtime validation.
- Workflow exports demonstrate intended automation paths, not proof that all credentials and external integrations are currently configured.

**Takeaway**

Use workflow automation for orchestration and integrations, but keep complex application logic in code when it benefits from clearer contracts and independent tests.

### 6. FastAPI + n8n — separate orchestration from core services

As the scope expanded, the design moved toward a dedicated FastAPI backend working alongside n8n.

| Layer | Intended responsibility |
|---|---|
| Browser extension / chat interface | Capture the user's question and relevant page context |
| n8n | Schedules, triggers, workflow routing, and external integration orchestration |
| FastAPI | API contracts and application services |
| RAG services | Chunking, embeddings, vector retrieval, keyword retrieval, ranking, and grounded context |
| Data / knowledge layer | Indexed website content and approved supplementary references |

The reviewed backend snapshot contains FastAPI routes and services for ingestion, chat, retrieval, RFP analysis, feedback, crawling, and competitive intelligence.

**Why this separation was useful**

- Core logic can be tested without executing an entire automation workflow.
- Workflow definitions can focus on when and how services are called.
- Backend APIs create explicit boundaries between automation and application behaviour.
- Retrieval and RFP logic can evolve without rebuilding every workflow.
- Integrations can be replaced more selectively.

This is the direction represented by the reviewed source snapshot, not a claim of a fully deployed production system.

## Decision matrix: what each stage contributed

| Platform / approach | Main value during exploration | Main constraint or reason to evolve |
|---|---|---|
| Microsoft Copilot | Quick validation of a conversational product / RFP assistant | Limited control for the intended broader workflow |
| Copilot Studio | More configurable agent and knowledge-source exploration | Paid licensing / usage |
| Power Automate | Document-oriented workflow prototype | Source-count and AI capacity constraints in the evaluated setup |
| Flowise | Visual RAG learning and experimentation | No complete workflow export in the reviewed archive; broader control still needed |
| n8n | Flexible, modular orchestration | Security and operational responsibilities required deliberate design |
| FastAPI + n8n | Separation of application services and workflow orchestration | More engineering responsibility: APIs, testing, deployment, monitoring, and security |

This is a qualitative decision record based on the project's sequence and constraints. It is not a scored benchmark or a claim that one platform is objectively superior.

## What the research changed about the product

The platform journey also changed the product thinking:

1. **From a single RFP bot to shared product knowledge.** RFP analysis depends on reliable product facts, so reusable product Q&A became a foundation.
2. **From one source to two source families.** Published website content and approved supplementary documents serve different knowledge needs.
3. **From a single flow to modular responsibilities.** Ingestion, chat, feedback, freshness, and competitive updates became distinct workflow concerns.
4. **From workflow-only logic to a service boundary.** FastAPI became the home for core application services while n8n handled orchestration.
5. **From internal Q&A to contextual research.** The browser assistant and battlecard idea extended the same evidence-retrieval foundation to competitor webpages.

## What I would validate before calling the stack production-ready

- Compare platform costs and licensing using the actual intended user count and usage volume.
- Threat-model the self-hosted automation and backend deployment.
- Review authentication, authorization, secret storage, network exposure, and tenant isolation.
- Add integration tests for every n8n-to-FastAPI contract.
- Test workflow retries, duplicate events, timeouts, and partial failures.
- Build a representative evaluation set for retrieval quality and answer faithfulness.
- Validate RFP assessments with subject-matter reviewers.
- Run an end-to-end browser battlecard test with approved, source-controlled pages.
- Measure operational cost, latency, freshness, and human-review effort during a pilot.

## Key lesson

**The best platform was not selected in one step.** The project moved from quick agent experiments to workflow automation, visual RAG exploration, modular orchestration, and finally a service-oriented backend because the requirements became clearer with every experiment.

The most important outcome of the research was not a tool name. It was a clearer architecture: keep knowledge retrieval evidence-based, keep workflows modular, keep core services testable, and make uncertainty visible to the people using the assistant.

---

*Portfolio note: This chapter records the user's described exploration and the implementation evidence available in the reviewed project snapshot. It intentionally avoids invented performance benchmarks, universal pricing claims, and claims of production readiness.*
