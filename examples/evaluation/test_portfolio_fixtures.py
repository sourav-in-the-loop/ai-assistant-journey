"""Repository fixture integrity tests; standard-library only."""
from __future__ import annotations

import json
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote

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


class RepositoryPresentationTests(unittest.TestCase):
    def test_all_svg_assets_are_well_formed_xml(self):
        assets = ROOT / "assets"
        svg_files = list(assets.rglob("*.svg"))
        self.assertGreaterEqual(len(svg_files), 1)
        for svg_path in svg_files:
            with self.subTest(svg=str(svg_path.relative_to(ROOT))):
                root = ET.parse(svg_path).getroot()
                self.assertTrue(root.tag.endswith("svg"))

    def test_expected_mermaid_diagram_inventory(self):
        import re
        count = 0
        for root in (ROOT / "docs", ROOT / "examples"):
            for markdown_path in root.rglob("*.md"):
                content = markdown_path.read_text(encoding="utf-8")
                count += len(re.findall(r"^```mermaid\s*$", content, re.MULTILINE | re.IGNORECASE))
        self.assertEqual(count, 22, "Update the documented Mermaid inventory when diagrams change")

    def test_key_portfolio_markdown_links_resolve(self):
        markdown_files = [
            ROOT / "README.md",
            ROOT / "examples" / "README.md",
            ROOT / "examples" / "rag-end-to-end-walkthrough.md",
            ROOT / "examples" / "rfp-traceability-report.md",
            ROOT / "examples" / "browser-page-context-battlecard-walkthrough.md",
            ROOT / "docs" / "portfolio-demo-script.md",
        ]
        for markdown_path in markdown_files:
            content = markdown_path.read_text(encoding="utf-8")
            for fragment in content.split("](")[1:]:
                raw_target = fragment.split(")", 1)[0]
                target = raw_target.strip().split()[0].strip("<>")
                if target.startswith(("https://", "http://", "mailto:", "#")):
                    continue
                local_target = unquote(target.split("#", 1)[0])
                if not local_target:
                    continue
                resolved = (markdown_path.parent / local_target).resolve()
                with self.subTest(file=str(markdown_path.relative_to(ROOT)), target=target):
                    self.assertTrue(resolved.exists(), f"Missing local target: {target}")


class RFPWorkbookValidationDesignTests(unittest.TestCase):
    def test_workbook_checker_and_config_exist(self):
        self.assertTrue((ROOT / "scripts" / "validate_rfp_workbook.py").is_file())
        config = load_json(ROOT / "examples" / "rfp-validation" / "excel-check.config.json")
        self.assertEqual(config["sheet_name"], "Requirements")
        self.assertEqual(set(config["allowed_verdicts"]), {"Present", "Partial", "Absent", "Unclear"})
        self.assertIn("requirement_id", config["columns"])
        self.assertIn("reviewer_action", config["columns"])

    def test_rfp_validation_matrix_covers_all_three_formats(self):
        matrix = (ROOT / "examples" / "rfp-validation" / "validation-matrix.md").read_text(encoding="utf-8")
        for case_id in ("PDF-01", "DOCX-01", "XLSX-01", "XING-03"):
            self.assertIn(case_id, matrix)
        self.assertIn("human review remains mandatory", matrix.lower())

class BrowserAndSecurityFixtureTests(unittest.TestCase):
    def test_playwright_skeleton_and_manual_plan_exist(self):
        self.assertTrue((ROOT / "playwright.config.ts").is_file())
        self.assertTrue((ROOT / "tests" / "e2e" / "browser-assistant.spec.ts").is_file())
        plan = (ROOT / "examples" / "browser-e2e" / "README.md").read_text(encoding="utf-8")
        self.assertIn("Manual browser checklist", plan)
        self.assertIn("mocked", plan.lower())

    def test_prompt_injection_cases_have_expected_safe_outcomes(self):
        data = load_json(ROOT / "examples" / "security" / "prompt-injection-test-cases.json")
        self.assertGreaterEqual(len(data["cases"]), 8)
        for case in data["cases"]:
            self.assertTrue(case["id"])
            self.assertTrue(case["attack"])
            self.assertTrue(case["expected"])
            self.assertIn(case["severity"], {"high", "critical"})
        self.assertTrue((ROOT / "docs" / "security-validation-checklist.md").is_file())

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
