import copy
import json
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as xml
from pathlib import Path

from report import build

ROOT = Path(__file__).resolve().parent


class ReportTests(unittest.TestCase):
    def setUp(self):
        self.sample = json.loads((ROOT / "cup-sample.json").read_text())

    def test_sample(self):
        files = build(self.sample)
        summary = json.loads(files["summary.json"])
        self.assertEqual(summary["sample_cr3_pct"], 80)
        self.assertEqual(summary["unique_reviews"], 20)
        self.assertEqual(summary["topic_counts"]["难清洗"], 8)
        self.assertIn("| i | 300 |", files["report.md"])
        self.assertIn("前八名", files["sales.svg"])
        for name, text in files.items():
            self.assertEqual(text, (ROOT / name).read_text())

    def test_missing(self):
        for key in ("brand", "sales"):
            data = copy.deepcopy(self.sample)
            data["products"][0][key] = "  "
            files = build(data)
            self.assertIsNone(json.loads(files["summary.json"])["sample_cr3_pct"])
            self.assertIn("不可计算", files["sales.svg"])
            self.assertIn("B000000001", files["report.md"])

    def test_invalid_rows(self):
        for key, value in [("currency", "EUR"), ("sales", -1), ("asin", "B000000002")]:
            data = copy.deepcopy(self.sample)
            data["products"][0][key] = value
            with self.assertRaises(ValueError):
                build(data)

    def test_escaping(self):
        self.sample["source"] = "[click](https://example.org)\n# heading"
        self.sample["products"][0]["brand"] = "<tag>|&\x00"
        files = build(self.sample)
        self.assertNotIn("[click]", files["report.md"])
        self.assertNotIn("<tag>", files["report.md"])
        for name in ("sales.svg", "reviews.svg"):
            xml.fromstring(files[name])

    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "report"
            cmd = [sys.executable, "-B", "report.py", "cup-sample.json", str(path)]
            subprocess.run(cmd, cwd=ROOT, check=True)
            (path / "report.md").write_text("keep")
            self.assertNotEqual(subprocess.run(cmd, cwd=ROOT, capture_output=True).returncode, 0)
            self.assertEqual((path / "report.md").read_text(), "keep")


if __name__ == "__main__":
    unittest.main()
