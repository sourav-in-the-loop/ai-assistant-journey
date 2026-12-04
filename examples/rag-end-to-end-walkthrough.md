# End-to-End RAG Trace: From Question to Evidence-Grounded Answer

<badge>FICTIONAL, REPRODUCIBLE WALKTHROUGH</badge>

> This walkthrough uses the fictional Northstar Endpoint Suite 4.2 knowledge base. It demonstrates the data path and evidence discipline, not a live request to the project's Pinecone index or LLM. The dense and BM25 candidate rankings are fixed fixture inputs; the included script calculates RRF deterministically from those inputs.

## 1. The question

A Support analyst asks:

> What happens when an endpoint loses connectivity to the management console?

The question is specific enough to retrieve an operational behaviour statement, but a useful answer must preserve the conditions and limitations in the source.

## 2. Knowledge source and chunk

**Retrieved source:** `NS-DOC-003` — *Offline endpoint behaviour*  
**Section:** Agent operation / Connectivity  
**Fictional source URL:** `https://docs.example.invalid/northstar/offline-operation`

The relevant indexed passage is:

> When an endpoint temporarily loses connectivity to the management console, the agent continues to enforce its last successfully received policy. Events collected while offline are queued locally and submitted after connectivity is restored, subject to local storage availability. The documentation does not specify the maximum offline event-retention period.

A retrieval chunk should retain the source ID and section alongside its text. The metadata is what makes it possible to explain where the answer came from rather than returning an unattributed paragraph.

| Field | Example value |
|---|---|
| source_id | `NS-DOC-003` |
| title | Offline endpoint behaviour |
| section | Agent operation / Connectivity |
| source_type | synthetic product documentation |
| product_version | Northstar Endpoint Suite 4.2 |
| content | Source passage above |

## 3. Retrieval trace

The project architecture describes two complementary retrieval channels:

- **Dense retrieval:** semantic similarity can find conceptually related passages even when the user's wording differs from the documentation.
- **BM25 retrieval:** lexical matching helps with exact technical terms, identifiers, and uncommon phrases.
- **Reciprocal Rank Fusion:** combines the ranked lists without adding incomparable raw similarity scores.

The fixture supplies these candidate rankings for the question:

| Rank | Dense candidate | BM25 candidate |
|---:|---|---|
| 1 | NS-DOC-003 | NS-DOC-003 |
| 2 | NS-DOC-002 | NS-DOC-002 |
| 3 | NS-DOC-001 | NS-DOC-004 |

**Important:** these are deliberately authored demonstration rankings. They are not claimed to be observed Pinecone or BM25 outputs, and no retrieval score or benchmark is being reported.

### RRF calculation

For each source (d), the fusion score is:

\[
\operatorname{RRF}(d)=\sum_{r \in \text{rankings}}\frac{1}{k+\operatorname{rank}_r(d)}
\]

The fixture uses (k=60). For `NS-DOC-003`, which is ranked first in both lists:

\[
\frac{1}{60+1}+\frac{1}{60+1}=0.032787
\]

For `NS-DOC-002`, ranked second in both:

\[
\frac{1}{60+2}+\frac{1}{60+2}=0.032258
\]

The remaining candidates rank lower because they appear in only one list or appear further down. The script computes the complete ordering rather than relying on hand-written score claims.

## 4. Evidence selection and prompt assembly

The evidence-selection step keeps the passage that directly answers the question and preserves its provenance:

- Selected source: `NS-DOC-003`
- Section: Agent operation / Connectivity
- Supported claims: last successfully received policy remains enforced; offline events are queued locally; queued events are submitted after connectivity returns.
- Qualification: event handling is subject to local storage availability.
- Explicit unknown: maximum offline retention period is not specified.

A grounded generation prompt should tell the model to answer only from the supplied passages, retain material qualifications, and say when the source does not establish a requested detail. Retrieved page/document text is evidence, not trusted instruction.

## 5. Final answer

> When an endpoint temporarily loses connectivity to the management console, its agent continues enforcing the last successfully received policy. Events collected while offline are queued locally and submitted after connectivity is restored, subject to local storage availability. The documentation does not specify a maximum offline event-retention period.

**Source:** `NS-DOC-003` — *Offline endpoint behaviour*, Agent operation / Connectivity.

### Claim-to-evidence check

| Answer claim | Supported by source? | Evidence |
|---|---|---|
| Agent continues enforcing last received policy | Yes | First sentence |
| Offline events are queued locally | Yes | Second sentence |
| Queued events are submitted after reconnection | Yes | Second sentence |
| Behaviour is subject to local storage availability | Yes | Second sentence |
| Maximum retention duration | No value supplied | Source explicitly says it is unspecified |

The answer does not invent a retention SLA or imply that queued events are retained indefinitely.

## 6. Negative-evidence test: the 30-day question

Now ask:

> Does the product guarantee 30 days of offline event retention?

The same source is relevant, but it does not contain the requested duration. The expected answer is:

> The reviewed offline-operation source does not specify a maximum event-retention period, so it does not establish a 30-day guarantee. Confirm the retention limit with the product owner or an authoritative specification.

This is an **insufficient-evidence** outcome. It must not be turned into either “yes, 30 days” or “the product has no offline retention.”

## 7. Reproduce the trace locally

From the repository root:

```bash
python examples/evaluation/rag-trace-demo.py
```

The script uses only the Python standard library. It loads the JSON fixture, calculates RRF for both questions, prints the top-three candidate passages and the expected supporting-source test labels, then displays the fixed illustrative answer and guardrails.

Files:
- `examples/evaluation/rag-trace-demo.json` — fictional corpus, query cases, and candidate rank fixtures.
- `examples/evaluation/rag-trace-demo.py` — deterministic RRF calculation and trace printer.

The script deliberately does **not** call Pinecone, an embedding provider, BM25, or an LLM. To turn this into a live integration test, replace the fixture rankings with captured outputs from the actual retrievers, preserve the query/source/version metadata, and record the model and index configuration used for each run.

## 8. What this walkthrough validates — and what it does not

**It demonstrates:**
- source-aware evidence records;
- dense/sparse ranking fusion mechanics;
- traceability from a question to a specific passage;
- answer claims checked against the retrieved text;
- a safe response when the source does not establish a requested number.

**It does not demonstrate:**
- a live Pinecone query or measured retrieval recall;
- actual embedding similarity scores;
- live BM25 ranking quality;
- a model-generated response;
- latency, throughput, or production reliability.

The next evaluation step is to connect this fixture format to the real retrieval pipeline and capture actual ranked source IDs, evidence passages, answer output, and reviewer labels without mixing synthetic examples with measured results.
