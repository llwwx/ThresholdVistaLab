"""Regression cases for error cost."""

import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

import thresholdvistalab as tool

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def load(name="error-cost"):
    return json.loads((EXAMPLES / (name + ".json")).read_text(encoding="utf8"))


def check(**changes):
    return tool.analyze({**load(), **changes}, EXAMPLES)


class ErrorCostTest(unittest.TestCase):
    def test_example_and_cli(self):
        payload = load()
        expected = load("error-cost.report")
        self.assertEqual(tool.analyze(payload, EXAMPLES), expected)
        self.assertEqual(payload, load())
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(tool.main([str(EXAMPLES / "error-cost.json"), "--json"]), 1)
        self.assertEqual(json.loads(output.getvalue()), expected)

    def test_unrepresentable_input(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "input.json"
            for invalid in ("1e999", "[" * 10000 + "0" + "]" * 10000):
                path.write_text(
                    json.dumps(load())[:-1] + ', "extra":' + invalid + "}", encoding="utf8"
                )
                stderr, stdout = io.StringIO(), io.StringIO()
                with redirect_stdout(stdout), redirect_stderr(stderr):
                    self.assertEqual(tool.main([str(path), "--json"]), 2)
                self.assertFalse(stdout.getvalue())
                self.assertIn("input error:", stderr.getvalue())

    def test_curve_and_budget(self):
        report = check()
        self.assertEqual([x["cost"] for x in report["details"]["curve"]], [6, 3, 0, 20])
        self.assertEqual(report["details"]["failures"], ["cost"])
        self.assertTrue(check(error_costs={"fp": 3, "fn": 10, "max_total": 3})["ok"])

    def test_operating_point_and_ties(self):
        records = [{"score": 0.5, "truth": label} for label in (True, False)]
        report = check(records=records, thresholds=[0.6, 0.4, 0.4], operating_threshold=0.5)
        self.assertEqual([r["cost"] for r in report["details"]["curve"]], [3, 3, 10])
        self.assertEqual(report["summary"]["thresholds"], 3)

    def test_descriptive_only(self):
        data = load()
        del data["operating_threshold"]
        with self.assertRaisesRegex(ValueError, "operating_threshold"):
            tool.analyze(data, EXAMPLES)
        del data["error_costs"]["max_total"]
        self.assertTrue(tool.analyze(data, EXAMPLES)["ok"])

    def test_invalid_costs(self):
        for costs in (
            None,
            {},
            {"fp": True, "fn": 1},
            {"fp": 1, "fn": -1},
            {"fp": 1, "fn": 1, "other": 0},
        ):
            with self.assertRaises(ValueError):
                check(error_costs=costs)
