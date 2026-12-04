# Live RAG Evaluation Report

<badge>RUN TEMPLATE — NO LIVE RESULTS RECORDED</badge>

## Run metadata

| Field | Value |
|---|---|
| Git commit | `[record commit SHA]` |
| Environment | `[local / staging]` |
| API endpoint | `[base URL; do not include secrets]` |
| Dataset | `live-rag-evaluation-smoke-tests v1.0` |
| Run date | `[UTC timestamp]` |
| Retrieval k | `5` |
| Auth mode | `[API key / bearer / none]` |

## Results

| Metric | Result |
|---|---:|
| Queries executed | Not run |
| HTTP success rate | Not run |
| Mean Recall@5 | Not run |
| Mean evidence precision@5 | Not run |
| Lexical answer-check proxy | Not run |
| Semantic faithfulness | Not measured |

## Interpretation

The harness computes Recall@k and evidence precision only if the API response exposes retrieved source IDs at the configured JSON path. If it does not, those metrics remain null. The answer phrase check is a deterministic lexical proxy; it is not a semantic entailment test and must not be labelled a faithfulness score.

For a defensible faithfulness result, preserve the actual retrieved passages and use expert-labeled claim-to-evidence annotations or a separately validated evaluator. Record its rubric and human agreement.

## Per-case review

| Case | HTTP status | Expected source found? | Answer supported? | Reviewer notes |
|---|---|---|---|---|
| RET-001 | Not run | Not run | Not run | |
| RET-002 | Not run | Not run | Not run | |
| RET-003 | Not run | Not run | Not run | |
| RET-004 | Not run | Not run | Not run | |
| RET-005 | Not run | Not run | Not run | |
| RET-006 | Not run | Not run | Not run | |

## Limitations / follow-up

- Confirm the endpoint request schema and response JSON paths for the exact deployed API version.
- Confirm the test index contains the synthetic source IDs in this dataset.
- Run against a non-production test environment.
- Review raw outputs with sensitive fields removed.
- Do not publish accuracy/recall/faithfulness numbers until the run is complete and the metric semantics are verified.
