"""Repository fixture integrity tests; standard-library only."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EVAL = ROOT / "examples" / "evaluation"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def rrf(rankings: list[list[str]], k: int) -> list[tuple[str, float]]:
    scores: dict[str, float] = {}
    for ranking in rankings:
        for rank, source_id in enumerate(ranking, 1):
            scores[source_id] = scores.get(source_id, 0.0) + 1 / (k + rank)
    return sorted(scores.items(), key=lambda item: (-item[1], item[0]))


class RAGTraceFixtureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load_json(EVAL / "rag-trace-demo.json")
        cls.corpus = {row["source_id"]: row for row in cls.data["corpus"]}

    def test_all_ranked_sources_exist(self):
        for case in self.data["cases"]:
            ranked = set(case["dense_ranked_source_ids"] + case["bm25_ranked_source_ids"])
            self.assertTrue(ranked.issubset(self.corpus.keys()), case["id"])
            self.assertTrue(set(case["expected_evidence_source_ids"]).issubset(self.corpus.keys()))

    def test_rrf_ranks_expected_evidence_first(self):
        for case in self.data["cases"]:
            fused = rrf(
                [case["dense_ranked_source_ids"], case["bm25_ranked_source_ids"]],
                self.data["rrf_k"],
            )
            self.assertEqual(fused[0][0], case["expected_evidence_source_ids"][0], case["id"])

    def test_answers_preserve_required_qualifications(self):
        offline = next(c for c in self.data["cases"] if c["id"] == "RAG-TRACE-001")
        self.assertIn("last successfully received policy", offline["answer"])
        self.assertIn("local storage availability", offline["answer"])
        self.assertIn("does not specify", offline["answer"])
        retention = next(c for c in self.data["cases"] if c["id"] == "RAG-TRACE-002")
        self.assertIn("does not establish a 30-day guarantee", retention["answer"])

    def test_every_case_has_explicit_guardrails(self):
        for case in self.data["cases"]:
            self.assertTrue(case["must_not"], case["id"])


class RFPTraceabilityFixtureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load_json(ROOT / "examples" / "rfp-traceability-report.json")
        cls.sources = {row["source_id"] for row in cls.data["source_register"]}

    def test_summary_counts_reconcile(self):
        requirements = self.data["requirements"]
        summary = self.data["summary"]
        self.assertEqual(len(requirements), summary["requirements_total"])
        for verdict in ("Present", "Partial", "Absent", "Unclear"):
            self.assertEqual(
                sum(row["verdict"] == verdict for row in requirements),
                summary[verdict.lower()],
            )

    def test_every_evidence_reference_resolves(self):
        for requirement in self.data["requirements"]:
            self.assertTrue(requirement["evidence"], requirement["requirement_id"])
            for evidence in requirement["evidence"]:
                self.assertIn(evidence["source_id"], self.sources)

    def test_unclear_requirements_have_reviewer_actions(self):
        for requirement in self.data["requirements"]:
            if requirement["verdict"] == "Unclear":
                self.assertTrue(requirement["reviewer_action"])
                self.assertTrue(requirement["gap"])

    def test_report_is_not_marked_approved(self):
        self.assertIn("Draft", self.data["review_status"])
        self.assertIn("human review", self.data["review_status"].lower())
        self.assertIn("not", self.data["decision_boundary"].lower())


if __name__ == "__main__":
    unittest.main(verbosity=2)
