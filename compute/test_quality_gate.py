"""Regression fixtures: run on the authorized GitHub Actions runner.
Never modify historical results; each case uses a temporary copy.
"""
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent
GATE = ROOT / "quality_gate.py"

class GateTests(unittest.TestCase):
    def run_case(self, stage="cobaya", mutate=None, expected=0):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            shutil.copytree(ROOT / "results", root / "results",
                            ignore=shutil.ignore_patterns("*d2*"))
            p = root / "results" / f"control-{stage}-001.json"
            if mutate:
                mutate(p)
            run = subprocess.run([sys.executable, str(GATE), "--root", tmp,
                                  "--through", stage], capture_output=True, text=True)
            self.assertEqual(run.returncode, expected, run.stdout + run.stderr)
            self.assertEqual(json.loads(run.stdout)[stage],
                             "passed" if expected == 0 else "failed")

    def test_positive(self):
        for stage in ("core", "camb", "class", "cobaya"):
            with self.subTest(stage=stage):
                self.run_case(stage)

    def test_negative(self):
        def replace(p, old, new):
            raw = p.read_text()
            self.assertIn(old, raw)
            p.write_text(raw.replace(old, new, 1))
        cases = [
            ("missing result", lambda p: p.unlink()),
            ("missing freeze", lambda p: p.with_suffix(".freeze.txt").unlink()),
            ("empty freeze", lambda p: p.with_suffix(".freeze.txt").write_text("")),
            ("wrong freeze pin", lambda p: p.with_suffix(".freeze.txt").write_text(
                p.with_suffix(".freeze.txt").read_text().replace("numpy==2.2.6", "numpy==0.0"))),
            ("wrong JSON pin", lambda p: replace(p, '"2.2.6"', '"0.0"')),
            ("NaN", lambda p: replace(p, "67.4", "NaN")),
            ("infinity", lambda p: replace(p, "67.4", "Infinity")),
            ("overflow", lambda p: replace(p, "67.4", "1e999")),
            ("duplicate key", lambda p: replace(p, '"H0": 67.4', '"H0": 0, "H0": 67.4')),
            ("boolean", lambda p: replace(p, "67.4", "true")),
            ("wrong H0", lambda p: replace(p, "67.4", "70.0")),
            ("wrong h", lambda p: replace(p, "0.674", "0.7")),
            ("wrong discrepancy", lambda p: replace(p, "0.00022605014161625192", "0.01")),
            ("solver disagreement", lambda p: replace(p, "0.8229439626158279", "0.9")),
            ("wrong likelihood", lambda p: replace(p, "-2.0", "-1.0")),
        ]
        for name, mutate in cases:
            with self.subTest(case=name):
                self.run_case(mutate=mutate, expected=1)

if __name__ == "__main__":
    unittest.main(verbosity=2)
