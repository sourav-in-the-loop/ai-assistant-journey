<p align="center">
  <img src="../assets/modular-n8n-workflows.svg" alt="Four independent n8n workflows connected to FastAPI endpoints" width="100%"/>
</p>

# Modular n8n Workflows: Designing for Maintainability

## Why the automation was split into separate workflows

As the assistant grew beyond a basic document Q&A flow, the automation was separated into smaller, purpose-specific n8n workflows instead of keeping ingestion, freshness checks, feedback handling, and competitive research inside one large workflow.

The goal was long-term maintainability: each workflow has a clear responsibility, its own trigger, and a smaller execution path. This makes it easier to inspect failures, change one capability without unnecessarily touching the others, and add integrations incrementally.

The exported workflow definitions show four separate automation patterns. Schedule and manual triggers are included where appropriate so a workflow can run periodically or be tested on demand.

## Workflow map

| Workflow | Trigger | Main responsibility | Integration boundary | Evidence status |
|---|---|---|---|---|
| Document ingestion | Every 6 hours + manual | Read Markdown files from cloud storage and submit them for indexing | FastAPI `/api/v1/ingest` | Defined in workflow JSON |
| Documentation freshness | Weekly (Monday, 03:00) + manual | Crawl documentation, compare changes, and prepare a change summary | FastAPI `/api/v1/crawl` | Defined; notification destination is a placeholder |
| Feedback processing | Webhook | Normalize user ratings/comments, persist feedback, and flag negative ratings | FastAPI `/api/v1/feedback`, Gmail, Google Sheets | Defined in workflow JSON; credentials/configuration required |
| Competitive intelligence digest | Weekly (Monday, 07:00) + manual | Request a weekly competitor update and format the digest | FastAPI `/api/v1/weekly-digest` | Digest request/formatting defined; delivery and baseline storage are placeholders |

## 1. Document ingestion: cloud storage to the API

**Flow**

```text
Schedule (every 6 hours) ─┐
                          ├─> Find folder
Manual trigger ───────────┘      |
                                 v
                           List folder files
                                 |
                                 v
                           Filter Markdown
                                 |
                                 v
                           Download file
                                 |
                                 v
                           Shape payload
                                 |
                                 v
                         POST /api/v1/ingest
```

The workflow locates a configured documentation folder, lists its files, filters for `.md` files, downloads each matching file, and shapes the content into a document payload with metadata.

The workflow delegates the heavier RAG ingestion work to the FastAPI service. The API is the integration boundary for chunking, embedding generation, and vector-store upsert; those operations are not duplicated in the n8n workflow.

**Why this separation helps**
- Documentation retrieval and indexing can be maintained independently from chat and feedback.
- A manual trigger supports controlled runs during testing or after a documentation update.
- Metadata such as filename, section, and source type can travel with the document into the ingestion service.
- The API boundary keeps n8n focused on orchestration rather than embedding and vector database implementation.

**Configuration and review notes**
- The schedule is configured for a six-hour interval; the export alone does not prove that the workflow was enabled and running continuously.
- The example payload contains a product label. Public examples should replace real product/vendor names with a neutral placeholder.
- The workflow uses environment variables for the API base URL and API key. Real values must remain outside the repository.
- The code attempts to decode downloaded binary content as UTF-8. Validate this against the actual file types and n8n binary-data behavior before treating it as a robust general-purpose file parser.

## 2. Documentation freshness: detect changes before they become answer gaps

**Flow**

```text
Weekly trigger ──────┐
                     ├─> POST /api/v1/crawl
Manual trigger ──────┘          |
                                v
                         Any changes?
                          /        \
                       Yes          No
                        |            |
                        v            v
                 Format summary   No-change path
```

This workflow calls the backend crawler on a weekly schedule (Monday at 03:00 in the workflow configuration) or manually. The request includes a documentation root URL, a page limit, and a re-ingestion flag.

The API response is expected to include a change summary: new, changed, removed, and unchanged pages, along with the number of chunks ingested. n8n checks whether the combined new/changed/removed count is greater than zero and formats a human-readable summary when changes are detected.

**Why this separation helps**
- Freshness checks can run on their own cadence without coupling them to every chat request.
- Change summaries make documentation drift more visible to product/support owners.
- Removed or unpublished pages can be surfaced for review instead of silently being treated as current.
- The crawler and re-ingestion logic remain in the backend, while n8n handles scheduling and orchestration.

**Implementation boundary**
The export contains a sticky note describing a future Slack/Email notification connection. A sticky note is documentation on the canvas, not an executable notification node. The no-change branch is also represented by a canvas note rather than a connected notification/action node. Therefore, describe notification delivery as a planned extension point, not a completed integration.

## 3. Feedback processing: turn response ratings into a review signal

**Flow**

```text
Feedback webhook
       |
       v
Normalize payload
       |
       v
POST /api/v1/feedback
       |
       v
   Negative?
    /     \
  Yes      No
   |        |
   v        |
Gmail alert |
   |        |
   └───┬────┘
       v
Google Sheets log
       |
       v
Webhook response
```

The webhook accepts feedback from the client/extension. A Code node normalizes the message ID, session ID, rating, and optional comment before forwarding the payload to the FastAPI feedback endpoint.

The workflow then checks the rating. Negative feedback is routed to a Gmail alert intended to flag a possible answer or documentation gap. Feedback is also appended to a Google Sheets log for later review. The webhook returns a simple recorded status.

**Why this separation helps**
- Feedback collection is decoupled from the main answer-generation path.
- Negative ratings can be highlighted for human review.
- A spreadsheet provides a lightweight review queue while a more complete feedback dashboard or analytics layer is not yet available.
- The webhook/API contract allows the client and backend to evolve separately.

**Configuration and review notes**
- Gmail and Google Sheets credentials, destination email, and sheet ID must be configured in the n8n environment.
- The export uses a broad allowed-origin setting. Production deployments should restrict origins to trusted client domains.
- Confirm webhook response behavior for both rating branches in a live n8n test, especially when multiple downstream branches converge.
- A thumbs-down is a review signal, not proof that the answer was factually incorrect; human inspection is still needed.

## 4. Competitive intelligence: recurring research digest

**Flow**

```text
Weekly trigger ──────┐
                     ├─> POST /api/v1/weekly-digest
Manual trigger ──────┘             |
                                   v
                              Format digest
                                   |
                                   v
                         Delivery/storage extension
```

The workflow requests a weekly digest from the backend and formats the returned entries into a readable report. Each entry can include whether the source was fetched successfully, what changed, and why the update may matter to the organization.

The request also accepts a `previous_facts` object, which is intended to support week-over-week comparison when a previous baseline is supplied.

**Why this separation helps**
- Competitive research runs independently of product-document ingestion and user feedback.
- The backend owns fetching and extracting competitor facts; n8n owns the schedule and digest formatting.
- A previous-facts input creates a path toward tracking changes over time rather than repeatedly presenting the same information.

**Implementation boundary**
The export contains a sticky note describing possible Microsoft Teams, email, and Dataverse/Google Sheets destinations. Those are proposed connection points, not executable delivery nodes in this workflow export. The previous-facts baseline also needs a real storage/read step before week-over-week comparisons can be considered operational.

## The maintainability principles behind the design

1. **Single responsibility:** each workflow has one primary job—ingestion, freshness, feedback, or competitive intelligence.
2. **Independent scheduling:** periodic jobs run on their own cadence and do not need to be tied to chat traffic.
3. **Manual execution paths:** manual triggers make controlled testing and recovery runs easier.
4. **Clear service boundaries:** n8n orchestrates; FastAPI performs backend operations such as ingestion, crawling, feedback persistence, and digest generation.
5. **Configuration outside workflow logic:** API URLs, keys, email destinations, and sheet identifiers are supplied through environment variables.
6. **Incremental integration:** delivery channels and reporting destinations can be connected later without redesigning the core workflow.
7. **Honest operational status:** an exported workflow definition demonstrates intended structure and configuration, but does not by itself prove successful credentials, active schedules, production deployment, or end-to-end execution.

## Workflow map

![Five n8n workflows connected to FastAPI](../assets/n8n-fastapi-workflow-blueprints.svg)

See the [full workflow blueprint guide](workflow-blueprints.md) for node-by-node paths, API contracts, and implementation caveats.

## What this architecture improves—and what it does not guarantee

**Improves:** separation of concerns, readability, targeted debugging, independent scheduling, and the ability to extend one capability at a time.

**Does not automatically guarantee:** high availability, durable retries, exactly-once processing, monitoring/alerting, secure production access, or successful delivery to every external service. Those require runtime configuration, testing, observability, and operational controls beyond the workflow layout itself.

## Suggested portfolio demo

A short walkthrough can show the four workflows as separate canvases, then zoom into one representative path from each:
- Markdown file selection and API handoff.
- Weekly crawl response and change-summary formatting.
- Negative feedback branching to alerting and spreadsheet logging.
- Weekly digest request and formatted output.

Use sanitized screenshots or a short screen recording. Hide tenant names, real product names, webhook URLs, IDs, email addresses, credentials, and customer/document content before publishing.
