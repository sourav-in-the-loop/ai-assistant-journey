#!/usr/bin/env python3
"""Run a deterministic RRF + evidence-grounding walkthrough.

This is a teaching fixture, not a live Pinecone/embedding/BM25 integration.
The dense and BM25 rankings are explicitly authored inputs in the JSON file.
Only Python's standard library is required.
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA_PATH = HERE / "rag-trace-demo.json"


def reciprocal_rank_fusion(rankings: list[list[str]], k: int = 60) -> list[tuple[str, float]]:
    scores: dict[str, float] = {}
    for ranking in rankings:
        for rank, source_id in enumerate(ranking, start=1):
            scores[source_id] = scores.get(source_id, 0.0) + 1.0 / (k + rank)
    return sorted(scores.items(), key=lambda item: (-item[1], item[0]))


def main() -> None:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    corpus = {item["source_id"]: item for item in data["corpus"]}
    print(f"Dataset: {data['dataset']}")
    print("NOTICE: candidate rankings are fixture inputs, not live retrieval results.")

    for case in data["cases"]:
        fused = reciprocal_rank_fusion(
            [case["dense_ranked_source_ids"], case["bm25_ranked_source_ids"]],
            data["rrf_k"],
        )
        print("\n" + "=" * 78)
        print(f"{case['id']} | {case['query']}")
        print("Dense ranks :", " > ".join(case["dense_ranked_source_ids"]))
        print("BM25 ranks  :", " > ".join(case["bm25_ranked_source_ids"]))
        print("RRF ranking:")
        for source_id, score in fused:
            print(f"  {source_id}: {score:.6f}")

        top_k = fused[:3]
        selected = [source_id for source_id, _ in top_k]
        print("Top-3 retrieved context:", ", ".join(selected) or "(none)")
        print("Expected supporting source IDs (test oracle):", ", ".join(case["expected_evidence_source_ids"]))
        for source_id in selected:
            source = corpus[source_id]
            print(f"\n[{source_id}] {source['title']} — {source['section']}")
            print(source["content"])

        print("\nGrounded answer (fixed illustrative response; not LLM output):")
        print(case["answer"])
        print("\nGuardrails:")
        for rule in case["must_not"]:
            print(f"  - {rule}")


if __name__ == "__main__":
    main()
