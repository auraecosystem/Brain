import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from subprocess import CompletedProcess

from brain.predictive import PredictiveBridgeError, RscriptPredictiveBridge


class PredictiveBridgeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.script = Path(self.temp.name) / "bridge.R"
        self.script.write_text("# test stub", encoding="utf-8")
        self.csv = Path(self.temp.name) / "cohort.csv"
        self.csv.write_text("duration,event\\n1,1\\n", encoding="utf-8")
        self.bridge = RscriptPredictiveBridge(self.script)

    @patch("brain.predictive.subprocess.run")
    def test_creation_sends_json_and_returns_decoded_response(self, run):
        run.return_value = CompletedProcess(
            args=[], returncode=0,
            stdout='{"ok":true,"operation":"creation","mean":[10,11]}',
            stderr=""
        )
        rows = [
            {"year": year, "inventions": year - 1990}
            for year in range(2000, 2008)
        ]
        result = self.bridge.creation(rows, horizon=2)
        self.assertEqual(result["mean"], [10, 11])
        call = run.call_args
        self.assertEqual(call.args[0][0], "Rscript")
        self.assertFalse(call.kwargs["shell"])
        self.assertEqual(json.loads(call.kwargs["input"])["horizon"], 2)

    def test_creation_rejects_nonconsecutive_years(self):
        rows = [{"year": year, "inventions": 1} for year in range(2000, 2008)]
        rows[4]["year"] = 2010
        with self.assertRaises(ValueError):
            self.bridge.creation(rows)

    def test_creation_rejects_nan(self):
        rows = [{"year": year, "inventions": 1} for year in range(2000, 2008)]
        rows[0]["inventions"] = float("nan")
        with self.assertRaises(ValueError):
            self.bridge.creation(rows)

    def test_lifespan_requires_existing_file(self):
        with self.assertRaises(FileNotFoundError):
            self.bridge.lifespan(Path(self.temp.name) / "missing.csv")

    @patch("brain.predictive.subprocess.run")
    def test_nonzero_r_exit_becomes_bridge_error(self, run):
        run.return_value = CompletedProcess(
            args=[], returncode=2, stdout="", stderr="package missing"
        )
        rows = [{"year": year, "inventions": 1} for year in range(2000, 2008)]
        with self.assertRaisesRegex(PredictiveBridgeError, "package missing"):
            self.bridge.creation(rows)

    @patch("brain.predictive.subprocess.run")
    def test_invalid_json_becomes_bridge_error(self, run):
        run.return_value = CompletedProcess(
            args=[], returncode=0, stdout="not json", stderr=""
        )
        rows = [{"year": year, "inventions": 1} for year in range(2000, 2008)]
        with self.assertRaisesRegex(PredictiveBridgeError, "invalid JSON"):
            self.bridge.creation(rows)


if __name__ == "__main__":
    unittest.main()
