import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from thresholdvistalab import analyze

ROOT = Path(__file__).resolve().parents[1] / "examples"
GOOD = json.loads((ROOT / "clean.json").read_text(encoding="utf-8"))
BAD = json.loads((ROOT / "flagged.json").read_text(encoding="utf-8"))


class AcceptanceTest(unittest.TestCase):
    def test_positive(self):
        self.assertTrue(analyze(GOOD, ROOT)["ok"])

    def test_negative(self):
        self.assertFalse(analyze(BAD, ROOT)["ok"])

    def test_deterministic(self):
        self.assertEqual(analyze(GOOD, ROOT), analyze(GOOD, ROOT))

    def test_cli_positive_negative(self):
        for name, code in [("clean", 0), ("flagged", 1)]:
            with self.subTest(name=name):
                p = subprocess.run(
                    [
                        sys.executable,
                        "-m",
                        "thresholdvistalab",
                        str(ROOT / (name + ".json")),
                        "--json",
                    ],
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(p.returncode, code, p.stderr)
                self.assertEqual(json.loads(p.stdout), analyze(GOOD if code == 0 else BAD, ROOT))

    def test_invalid_json(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "bad.json"
            p.write_text('{"x":1,"x":2}', encoding="utf-8")
            r = subprocess.run(
                [sys.executable, "-m", "thresholdvistalab", str(p), "--json"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(r.returncode, 2)
            self.assertIn("duplicate JSON key", r.stderr)

    def test_tie_inclusion(self):
        self.assertEqual(analyze(BAD, ROOT)["details"]["operating"]["fp"], 1)

    def test_undefined_precision(self):
        self.assertIsNone(analyze(GOOD, ROOT)["details"]["curve"][-1]["precision"])

    def test_f1(self):
        self.assertAlmostEqual(analyze(GOOD, ROOT)["details"]["operating"]["f1"], 1)

    def test_random_against_confusion_oracle(self):
        import random

        rng = random.Random(18)
        records = [
            {"score": rng.randrange(11) / 10, "truth": bool(rng.randrange(2))} for _ in range(73)
        ]
        r = analyze({"records": records, "thresholds": [i / 10 for i in range(11)]}, ROOT)
        for row in r["details"]["curve"]:
            x = [(p["score"] >= row["threshold"], p["truth"]) for p in records]
            self.assertEqual(row["tp"], x.count((True, True)))
            self.assertEqual(row["fp"], x.count((True, False)))
            self.assertEqual(row["fn"], x.count((False, True)))
            self.assertEqual(row["tn"], x.count((False, False)))
