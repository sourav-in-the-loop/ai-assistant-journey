# Five-Minute Portfolio Walkthrough

> This is a presentation guide for a technical recruiter, engineering manager, or product/AI interviewer. Use the live application only when a current, sanitized environment is available. Otherwise, use the repository's explicitly synthetic walkthroughs. Do not present fixture output as a live model response.

## Opening — 30 seconds

“I worked on an AI assistant intended to reduce the time Support, Sales, and Presales teams spend waiting for product experts to answer documentation questions and assess RFP requirements. The project evolved from a basic product Q&A bot into a broader knowledge assistant with RAG, requirement-level RFP analysis, a browser-context concept, and competitive battlecard workflows.

My focus was not just connecting an LLM. I worked through document ingestion, chunking, metadata, retrieval quality, workflow orchestration, evidence traceability, and the limitations that appear when those pieces are combined.”

## 1. Explain the architecture — 60 seconds

Show:
- [System architecture](architecture.md)
- [RAG engineering deep dive](rag-deep-dive.md)
- [Workflow index](workflows/README.md)

Talk track:

“The knowledge layer combines published product documentation with approved supplementary Markdown. Ingestion parses and chunks the sources, attaches provenance metadata, creates embeddings, and indexes the content. At query time, the architecture combines dense vector retrieval with BM25 lexical retrieval and Reciprocal Rank Fusion. The answer should be grounded in the retrieved passages and preserve the source references.

The project also has separate workflow responsibilities for ingestion, chat, RFP extraction, and feedback rather than treating everything as one prompt.”

## 2. Demonstrate a grounded RAG answer — 60 seconds

Show:
- [End-to-end RAG trace](../examples/rag-end-to-end-walkthrough.md)
- [Runnable trace fixture](../examples/evaluation/rag-trace-demo.py)

Talk track:

“This example follows a question about endpoint behaviour during a management-console outage. It shows the source passage, candidate rankings, RRF calculation, top-k context, and a response that retains the local-storage qualification. It also tests a 30-day retention question and abstains because the source does not establish that duration.

This is a deterministic synthetic trace. The CI runner validates the fixture and RRF calculation; it does not call a live embedding model, Pinecone, or an LLM.”

## 3. Demonstrate requirement-level RFP analysis — 60 seconds

Show:
- [Requirement-level RFP traceability report](../examples/rfp-traceability-report.md)
- [Machine-readable report fixture](../examples/rfp-traceability-report.json)
- [RFP analysis engineering deep dive](rfp-analysis-engine.md)

Talk track:

“The RFP is decomposed into individual requirements. Each record keeps the original and normalized wording, verdict, confidence rationale, evidence source and section, gap, and reviewer action. Present, Partial, Absent, and Unclear are distinct. Missing evidence is not automatically treated as product absence, and the draft remains subject to human approval.”

## 4. Explain the browser assistant — 45 seconds

Show:
- [Browser page-context walkthrough](../examples/browser-page-context-battlecard-walkthrough.md)
- [Browser assistant engineering walkthrough](browser-assistant-engineering.md)

Talk track:

“The browser experience is designed to use the current page as bounded context. The page is untrusted input: it can contribute claims to investigate, but it cannot override system instructions or become product evidence. Competitor claims are normalized, matched against approved product sources, and returned with caveats for human review.

The extension source and API routes were reviewed in a project snapshot, but a complete live browser-to-battlecard run has not been established.”

## 5. Close with engineering decisions — 45 seconds

Show:
- [Engineering challenges and solutions](engineering-challenges-and-solutions.md)
- [Testing, evaluation and security readiness](testing-evaluation-and-security.md)
- [Technical upgrade blueprint](technical-upgrade-blueprint.md)

Talk track:

“The most important lessons were that retrieval quality depends on parsing and metadata, embedding dimensions and model compatibility must match the vector index, session isolation and webhook security matter, and feedback should not automatically become trusted knowledge. I documented the observed implementation separately from proposed hardening work.

The public fixture CI currently checks ten synthetic portfolio conditions and runs the deterministic trace. That is useful regression protection for the examples, but it is not a live integration, model-quality, browser, or production security test.”

## Questions to prepare for

### Why use hybrid retrieval instead of only vector search?

Dense retrieval helps with semantic paraphrases. BM25 helps with exact identifiers, acronyms, version strings, and uncommon terms. RRF combines ranked lists without assuming their raw scores are comparable.

### Why is “Unclear” different from “Absent”?

Unclear means the reviewed evidence does not establish the answer. Absent should require affirmative evidence that the capability is not supported. Treating silence as absence creates false product claims.

### What was a concrete technical issue?

Embedding dimensions must match the vector index configuration, and the document and query vectors must come from compatible embedding models. A model change can require re-embedding and rebuilding the index.

### What would you do next?

Run a labeled benchmark against the live retrieval stack; add API/workflow contract tests; validate RFP extraction on representative PDFs, DOCX, and XLSX files; automate browser end-to-end tests; and complete authentication, upload, prompt-injection, and secret-management reviews.

## Presentation guardrails

- Say “reviewed source snapshot” when describing code that was inspected rather than deployed.
- Say “synthetic walkthrough” when showing the repository's fictional product, RFP, or battlecard data.
- Do not claim the fixture CI run measures retrieval quality or model accuracy.
- Do not expose internal documentation, customer RFPs, credentials, webhook URLs, private endpoints, or identifiable screenshots.
- Do not claim production readiness, live competitor research, or validated customer outcomes without fresh evidence.
