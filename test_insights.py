import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from runpy import run_path

base = Path(__file__).resolve().parent
script = base / "scripts" / "insights.py"
example = base / "references" / "example.json"
summary = run_path(str(script))["summarize"]
ROUTES = ["amazon-analyse", "category-selection", "keyword-research",
          "review-analysis", "product-research"]


class InsightsTests(unittest.TestCase):
    def setUp(self):
        self.r = json.loads(example.read_text("utf-8"))

    def test_cr3(self):
        self.assertEqual(summary(self.r)["sample_cr3_pct"], 90)

    def test_missing(self):
        del self.r["products"][0]["sales"]
        self.assertIsNone(summary(self.r)["sample_cr3_pct"])

    def test_zero(self):
        for p in self.r["products"]:
            p["sales"] = 0
        self.assertIsNone(summary(self.r)["sample_cr3_pct"])

    def test_duplicate_asin(self):
        self.r["products"].append(self.r["products"][0])
        self.assertRaises(ValueError, summary, self.r)

    def test_dedup(self):
        self.assertEqual(summary(self.r)["topic_counts"], {"难清洗": 1})

    def test_conflicting_review(self):
        self.r["reviews"][0]["topics"] = ["漏水"]
        self.assertRaises(ValueError, summary, self.r)

    def test_missing_fields(self):
        p = self.r["products"][0]
        p.update(brand="  ", sales="")
        self.assertEqual(summary(self.r)["missing_sales_or_brand"],
                         [{"asin": p["asin"], "missing": ["brand", "sales"]}])

    def test_invalid_sales(self):
        for value in ("abc", "-1", "NaN", "Infinity"):
            self.r["products"][0]["sales"] = value
            self.assertRaisesRegex(ValueError, "B000000001", summary, self.r)

    def test_currency_and_period(self):
        for key, value in (("currency", "EUR"), ("period", "上一期")):
            self.r["products"][0][key] = value
            self.assertRaises(ValueError, summary, self.r)
            del self.r["products"][0][key]
        del self.r["currency"]
        self.assertRaises(ValueError, summary, self.r)

    def test_ties_casefold_and_rounding(self):
        rows = self.r["products"]
        for row, sales in zip(rows, [9000, 6000, 4999, 1]):
            row["sales"] = sales
        self.assertEqual(summary(self.r)["sample_cr3_pct"], 100.0)
        rows[3]["brand"] = " a "
        rows[3]["sales"] = 5000
        self.assertEqual(summary(self.r)["sample_cr3_pct"], 100.0)
        for row, brand in zip(rows, "ABCD"):
            row.update(brand=brand, sales=1)
        self.assertEqual(summary(self.r)["sample_cr3_pct"], 75)
        rows.reverse()
        self.assertEqual(summary(self.r)["sample_cr3_pct"], 75)

    def test_order_overlap(self):
        self.r["verified_facts"] = ["难清洗", " 难清洗 "]
        self.r["reviews"].extend([{"id": "r2", "topics": ["漏水"]},
                                  {"id": "r3", "topics": ["漏水"]}])
        result = summary(self.r)
        self.assertEqual(list(result["topic_counts"]), ["漏水", "难清洗"])
        self.assertEqual(result["handoff"]["verified_facts"], ["难清洗"])
        self.assertTrue(result["warnings"])

    def test_routes(self):
        for route in ROUTES:
            out = subprocess.check_output(
                [sys.executable, str(script), "--route", route], cwd=base, text=True)
            for section in ["## 输入", "## 必查项", "## 禁止项", "## 输出结构"]:
                self.assertIn(section, out)

    def test_unknown_route(self):
        result = subprocess.run(
            [sys.executable, str(script), "--route", "nope"],
            cwd=base, capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn("未知研究流程", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_route_field(self):
        self.r["route"] = "review-analysis"
        self.assertEqual(summary(self.r)["workflow"], "references/review-analysis.md")

    def test_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "data.json"
            cmd = [sys.executable, str(script), str(p)]
            p.write_text(json.dumps(self.r), encoding="utf-8")
            result = subprocess.run(cmd, cwd=tmp, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0)
            self.assertTrue(json.loads(result.stdout))
            self.r["products"][0]["currency"] = "EUR"
            p.write_text(json.dumps(self.r), encoding="utf-8")
            result = subprocess.run(cmd, cwd=tmp, capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            self.assertIn("币种", result.stderr)
            self.assertEqual(result.stdout, "")


if __name__ == "__main__":
    unittest.main(verbosity=2)
