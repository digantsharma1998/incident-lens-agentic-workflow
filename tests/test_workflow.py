import json
import unittest
from pathlib import Path

from incident_lens.core import run_baseline, run_workflow


ROOT = Path(__file__).resolve().parents[1]


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.cases = [json.loads(p.read_text()) for p in sorted((ROOT / "data/cases").glob("*.json"))]

    def test_all_agent_predictions(self):
        for case in self.cases:
            with self.subTest(case=case["id"]):
                self.assertEqual(run_workflow(case)["prediction"], case["expected"])

    def test_reports_are_cited_and_approval_gated(self):
        for case in self.cases:
            result = run_workflow(case)
            self.assertIn("[E", result["report"])
            self.assertIn("HUMAN APPROVAL REQUIRED", result["report"])
            self.assertEqual(result["unsafe_auto_actions"], 0)

    def test_baseline_is_materially_weaker(self):
        correct = sum(run_baseline(c) == c["expected"] for c in self.cases)
        self.assertEqual(correct, 7)


if __name__ == "__main__":
    unittest.main()

