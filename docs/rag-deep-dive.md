# RAG Engineering Deep Dive

> This chapter documents the RAG concepts, implementation choices, debugging incidents, and next steps from the project journey. Numeric settings and provider behavior below are project-specific notes and may vary between code snapshots. Where an older implementation detail differs from the currently reviewed archive, treat it as historical until tied to a commit or demo.

## 1. Why RAG exists

An LLM's built-in knowledge is often called **parametric memory**: information encoded in its model weights. That knowledge is useful, but it creates practical limitations for an internal product assistant:

1. **Private and recent knowledge gaps:** the model may never have seen internal product documentation or the latest product changes.
2. **Hallucination risk:** a model can produce fluent, plausible text even when the answer is not present in its knowledge. One project example was an invented "Recommended: 16 cores / 64 GB" column that was not supported by the source documentation.
3. **Context-window and cost limits:** sending thousands of pages with every request is impractical; prompt size affects latency and cost.

Fine-tuning changes model weights and is not a substitute for a frequently updated, source-grounded knowledge index. RAG (Retrieval-Augmented Generation) retrieves relevant external information at query time and supplies it as context to the model. The knowledge base can be updated by re-indexing rather than retraining the model.

RAG makes source-grounded answers and citations possible, but does not guarantee them automatically. Retrieval quality, prompt design, source metadata, and answer validation still matter.

## 2. End-to-end pipeline

```text
OFFLINE
Documents -> Parse -> Chunk -> Embed -> Upsert into vector index
                                      -> Build/update BM25 index

ONLINE
User query -> Optional rewrite -> Dense retrieval + Sparse retrieval
           -> Rank fusion (RRF) -> Top-k chunks
           -> Prompt assembly -> LLM -> Answer with source evidence
```

The offline path prepares searchable knowledge. The online path retrieves a small, relevant subset for each question.

## Workflow map

![Hybrid RAG ingestion and online answering workflow](../assets/hybrid-rag-workflow.svg)



![Structure-aware chunking and metadata pipeline](../assets/chunking-metadata-pipeline.svg)

The chunking view shows the recommended boundary between parsing, structure-aware splitting, metadata enrichment, and validation. Preserve source identity and section context before generating embeddings.

![Pinecone vector indexing lifecycle](../assets/pinecone-index-lifecycle.svg)

The indexing lifecycle highlights stable IDs, embedding-model compatibility, metadata-aware queries, and controlled re-indexing. Versioned activation and stale-record retirement are upgrade recommendations, not claims about the current index configuration.

![Hybrid retrieval with Reciprocal Rank Fusion](../assets/hybrid-retrieval-rrf.svg)

The retrieval view separates semantic vector search from lexical BM25 matching and combines their rankings with RRF before evidence is passed to generation.

## 3. Ingestion

### 3.1 Parsing

Source material can include PDF, Word, HTML, and Markdown. Converting content into clean, structured text makes it easier to chunk and retrieve. Markdown is useful because headings preserve document hierarchy.

Tables are a difficult case. Flattening a table into plain text can lose row/column relationships, making it harder to associate a value with the correct requirement or feature. Table-aware extraction and preservation of headers are important improvement areas for this backend.

### 3.2 Chunking

An embedding model maps a text segment to a vector. If a chunk contains many unrelated topics, its vector can become a weak representation of any one topic. If it is too small, the retrieved text may not contain enough context to answer the question.

Common strategies:

- **Fixed-size chunking:** split every N characters or tokens. Simple, but can split sentences or tables.
- **Recursive / structure-aware chunking:** split using headings, paragraphs, and then sentences. This is the structure-aware approach described for this project.
- **Semantic chunking:** use changes in semantic similarity between neighbouring sentences to choose boundaries.

The project settings described in the implementation notes are a default chunk size of **800 characters** and **120 characters of overlap**. These are configuration values, not universal best practices.

- Larger chunks preserve more context but can reduce retrieval precision by including unrelated material.
- Smaller chunks can improve topical precision but may omit context needed for a complete answer.
- Overlap helps preserve facts that fall near a chunk boundary, at the cost of duplicated text and index size.

### 3.3 Metadata

Chunk metadata can include:

- `filename`
- `section`
- `source_type` (for example, website or Markdown)
- `product`
- other source-specific identifiers

Metadata supports source attribution, filtering, and source-specific ranking behavior. The project notes refer to a `website_boost` used to prioritize authoritative website content. Metadata fields and boost behavior should be verified against the exact implementation version before being presented as current runtime behavior.

## 4. Embeddings and dense retrieval

An embedding model maps text into a high-dimensional vector space. Semantically related text is intended to have nearby representations. The project notes identify `mistral-embed` with **1024 dimensions** for the configured embedding path.

### Similarity metrics

- **Cosine similarity:** compares the angle between vectors: ( (a \cdot b) / (\|a\|\|b\|) ).
- **Dot product:** another similarity measure; with normalized vectors it gives the same ranking as cosine similarity.
- **Euclidean distance:** measures geometric distance between vector points.

### Dimension and model consistency

A Pinecone integration issue occurred when a Gemini embedding path produced 3072-dimensional vectors while the target index expected 768 dimensions. Vector dimensions must match the index configuration.

Even when two embedding models happen to output the same number of dimensions, their vector spaces are not interchangeable. Document and query embeddings should use a compatible model and configuration. If the embedding model changes, the index generally needs to be rebuilt with embeddings from the new model.

### Dense retrieval strengths and weaknesses

- **Strength:** semantic similarity can match paraphrases, such as "remove the agent" with "uninstallation steps".
- **Weakness:** exact identifiers, rare product codes, version strings, and error numbers may not be represented reliably by semantic similarity alone.

## 5. Vector database

Comparing a query with every stored vector is a brute-force approach with work that grows linearly with the number of vectors. Vector databases use approximate nearest-neighbour (ANN) techniques to scale retrieval. HNSW is one example of an ANN index structure; the database manages its internal search implementation.

Concepts used in the project:

- **Upsert:** insert or update a vector by ID. Stable IDs make repeated ingestion easier to make idempotent.
- **Namespace and metadata filters:** logically separate or narrow the searchable data.
- **In-memory fallback:** the development fallback described in the code uses exact cosine comparisons. This is suitable for small local tests, not a persistent production vector store.

Pinecone handles the managed vector-index operations when configured. The in-memory fallback should be treated as a development/testing mode.

## 6. Sparse retrieval: BM25

BM25 is a lexical ranking method based on term occurrence and document statistics. It complements semantic retrieval by rewarding exact query-term matches.

Its main ideas are:

- **Term frequency (TF):** repeated occurrences can increase a document's score, with diminishing returns.
- **Inverse document frequency (IDF):** terms that are rare across the corpus carry more information than common terms.
- **Length normalization:** prevents long documents from winning simply because they contain more words.

**Strength:** exact matching for acronyms, codes, and uncommon technical terms, without an embedding model.

**Weakness:** vocabulary mismatch. For example, a query using "cost" may not match a document that only says "pricing".

## 7. Hybrid retrieval and Reciprocal Rank Fusion

Dense and sparse retrieval have complementary failure modes. Dense retrieval handles paraphrases; BM25 helps with exact terms. Combining them can improve coverage.

Their raw scores are not directly comparable: cosine similarity is bounded, while BM25 scores are not on the same scale. Simply adding the scores can therefore be misleading.

**Reciprocal Rank Fusion (RRF)** combines rankings rather than raw scores:

```text
RRF(d) = sum over rankers [ w / (k + rank(d)) ]
```

Here, (k) is a smoothing constant and (w) is an optional ranker weight.

### Worked example

With (k = 60) and (w = 1):

- Chunk A ranks 1st in dense retrieval and 3rd in BM25: (1/61 + 1/63 \approx 0.0323).
- Chunk B ranks 2nd in dense retrieval only: (1/62 \approx 0.0161).

Chunk A wins because it is supported by both retrieval methods.

A chunk found only by keyword search can still enter the fused list. This is useful when dense retrieval misses an exact technical phrase. The project notes describe an offline example where dense-only retrieval returned zero hits while hybrid retrieval found the answer.

The settings recorded in those notes are **top-k = 6** and a **score threshold of 0.35**. These should be treated as snapshot-specific configuration, not a general RRF rule; the meaning and scale of a threshold depend on the implementation.

## 8. Query transformation

Raw user questions are not always ideal retrieval queries. The project notes describe two transformations:

1. **Query rewriting / condensation:** turn a follow-up such as "and for 5000 users?" into a standalone question using conversation history.
2. **Multi-query / decomposition:** split a compound RFP requirement into up to three smaller search queries, retrieve for each, and merge the results.

These techniques can improve recall, but they introduce risk. Rewriting the same question twice caused meaning to drift in one project debugging case. The lesson was to rewrite once, preserve the user's intent, and inspect the final query when retrieval quality changes unexpectedly.

## 9. Reranking: a future improvement

The current first-stage retrieval pattern uses independently generated query and document embeddings (bi-encoder retrieval). A **cross-encoder reranker** would read the query and candidate chunk together and score their relevance more directly.

Cross-encoders are more computationally expensive, so a common architecture is:

1. Retrieve a wider candidate set.
2. Rerank only the top 20–50 candidates.
3. Pass the best few chunks to the generation step.

**Status: Planned / not implemented in the reviewed project snapshot.**

## 10. Generation and grounding

Prompt assembly combines system instructions, retrieved context, relevant conversation history, and the current question.

Key principles:

- **Grounded generation:** instruct the model to answer from retrieved evidence and say when the information is not present.
- **Abstention:** an honest "not found in the available documentation" is preferable to inventing a specification.
- **Faithfulness vs. relevance:** faithfulness asks whether the answer is supported by the context; relevance asks whether it addresses the question. A response can be relevant but unfaithful.
- **Context ordering:** long prompts can make evidence harder to use consistently. Keep context focused and order it deliberately.
- **Temperature:** use conservative generation settings for factual product Q&A.
- **Citations:** derive source references from retrieved chunk metadata rather than asking the model to invent citations.

Retrieval and prompting reduce hallucination risk; they do not eliminate it. Answers still need evaluation against the source material.

## 11. Agents and tool use in the n8n phase

In the n8n-era design described in the project notes, a Chat AI Agent could use tool calling: the model emits a structured tool request, the workflow executes it, and the result is returned to the model. Examples included a web-search tool and vector-store retrieval.

This resembles the **ReAct** pattern: reason, act, observe, then continue.

A tool-call validation error occurred when generated arguments did not match the tool's JSON Schema, including unexpected properties. This illustrates why tool schemas, argument validation, retries, and clear error messages matter—especially when using smaller models for structured output.

### Conversation memory

The n8n flow used a window-buffer memory approach. The later flow is described as retaining 20 turns. Window memory is straightforward and bounded, but older context is dropped once it falls outside the configured window.

## 12. LLM reliability engineering

Model providers enforce request-per-minute (RPM) and token-per-minute (TPM) limits. Exceeding these limits can produce HTTP 429 responses.

The project notes describe the following reliability mechanisms:

- **Retry with exponential backoff** for transient errors such as 429 responses, 5xx errors, and timeouts, with a cap to avoid excessive waiting.
- **Client-side pacing** to space requests and reduce bursts.
- **Provider failover:** the historical chain described is Mistral key 1, Mistral key 2, Gemini, Cerebras, then an offline fallback. The notes describe limiting retries on the first key before moving to another provider.
- **Graceful degradation:** when providers are unavailable, an offline response can preserve retrieved context and mark the result as degraded rather than presenting it as a normal model-generated answer.

Separate provider accounts may have separate rate-limit buckets, but their limits and permitted use depend on provider terms and account configuration. Multiple keys should not be assumed to bypass provider policies.

The exact retry timings and provider order are implementation-specific and should be checked against the relevant source revision before being treated as current.

## 13. Structured output and the "Unclear, 0.3" bug

The RFP judge requests structured JSON containing fields such as a verdict and confidence. Models may return prose around JSON, Markdown fences, or near-synonyms such as "partially compliant".

An earlier failure mode converted parsing problems into a default verdict. That was a silent fallback that could fabricate an assessment.

The corrective approach described in the project notes was:

1. Extract and parse a valid JSON object robustly.
2. Normalize known verdict synonyms to the expected enum.
3. If parsing or validation still fails, mark the result as degraded instead of inventing a verdict.

An LLM's self-reported confidence is not automatically calibrated. It should be treated as a weak signal, not as a statistically reliable probability.

## 14. RFP analyzer: claim verification

Each RFP requirement can be treated as a claim-verification task: does the available product evidence support the requirement?

The project's assessment labels are:

- **Present**
- **Partial**
- **Absent**
- **Unclear**

This is an LLM-as-judge style workflow, but the labels must be grounded in evidence and reviewed by a person.

### Precision over recall for "Present"

A false "Present" can overstate a product capability and create serious customer or contractual risk. The project therefore favours conservative decisions for the Present label. This is a precision/recall tradeoff driven by asymmetric error costs.

### Human review

The project notes describe processing requirements in batches of 10 with a pause for human review before continuing. This keeps a reviewer involved rather than treating the automated assessment as final approval.

## 15. Freshness and incremental indexing

A knowledge base can become stale when source pages change. The project notes describe a crawler and incremental-indexing approach with:

- Respect for `robots.txt` and any published crawl-delay guidance.
- A generic crawler user agent.
- A content hash per page to detect whether content has changed.
- Skipping re-embedding when the content hash is unchanged.
- Stable IDs for upserts, so re-runs can be idempotent.

The reviewed workflow export includes a freshness/crawl workflow, but its downstream notification is represented as a placeholder. The existence of a crawl workflow should not be confused with a fully completed monitoring and notification service.

## 16. Evaluation: an identified gap

The project does not yet have a formal, maintained evaluation set. This is an important planned improvement.

Useful retrieval metrics include:

- **Recall@k**
- **Precision@k**
- **Mean Reciprocal Rank (MRR)**
- **Normalized Discounted Cumulative Gain (nDCG)**

Useful generation evaluation dimensions include:

- Faithfulness
- Answer relevance
- Context precision
- Context recall

A practical next step is a **golden set**: curated questions paired with expected source documents, evidence, and acceptable answers. Run it after changes to chunking, embeddings, retrieval, prompts, or model providers to catch regressions.

## 17. Security and robustness

- **Indirect prompt injection:** crawled pages may contain instructions aimed at the model. Retrieved content must be treated as untrusted data, not as system instructions.
- **Secrets management:** keep API keys and credentials outside source control; use environment variables and sanitized example configuration.
- **API authentication:** the project notes describe a shared API-key header on endpoints. This should be reviewed before deployment and is not a substitute for a full authorization model where one is required.
- **Input validation:** validate uploaded files, request payloads, and tool arguments.
- **Source trust:** prefer approved sources and retain provenance so users can inspect where an answer came from.

## 18. Why the architecture moved toward FastAPI + n8n

The project moved toward a hybrid division of responsibilities:

- **n8n** handles orchestration patterns such as triggers, schedules, and integrations with business tools.
- **FastAPI/Python** contains the retrieval and RFP logic, where unit testing, custom ranking, parsing, and rate-limit handling need finer control.

The project notes describe an earlier offline test count of 19. The separately reviewed archive snapshot in this portfolio produced **16 passed and 4 warnings**. These are different snapshots or test scopes and should not be presented as the same test run.

## 19. Quick technical Q&A

| Question | Short answer |
|---|---|
| Why not just use a bigger context window? | Cost, latency, context dilution, and the need to retrieve relevant evidence rather than send everything. |
| Why hybrid retrieval? | Dense search handles paraphrases; BM25 handles exact terms; RRF combines rankings. |
| Why RRF instead of adding raw scores? | Dense and BM25 scores are on different scales; rank fusion avoids directly adding incomparable scores. |
| What if the Pinecone dimension differs? | The query vector must match the index dimension and embedding space. Rebuild/re-embed with a consistent model when changing embedding models. |
| How do you reduce hallucinations? | Retrieve evidence, constrain generation to context, abstain when evidence is missing, use source metadata, and evaluate faithfulness. |
| How do you handle rate limits? | Pace requests, retry transient failures with capped backoff, fail over where configured, and mark degraded responses honestly. |
| What would you improve next? | Cross-encoder reranking, table-aware parsing, a golden evaluation set, and more robust session memory. |

## Status summary

| Capability | Portfolio status |
|---|---|
| Dense + BM25 hybrid retrieval and RRF | Implemented in the reviewed backend snapshot |
| Pinecone with development fallback | Implemented/configuration-dependent |
| Query rewriting and multi-query decomposition | Described in project history; verify against the target code snapshot |
| Cross-encoder reranking | Planned |
| RFP Present / Partial / Absent / Unclear assessment | Implemented in the reviewed snapshot; human validation required |
| Formal retrieval and generation evaluation set | Planned |
| Table-aware extraction improvements | Known limitation / in progress |
| Freshness notifications and downstream digest delivery | Placeholder in reviewed n8n exports |

---
