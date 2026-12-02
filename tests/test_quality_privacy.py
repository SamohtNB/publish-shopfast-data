import csv
import importlib.util
import tempfile
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
SCRIPT = _HERE.parent / "scripts" / "quality_privacy.py"
if not SCRIPT.exists():
    SCRIPT = _HERE / "quality_privacy.py"
spec = importlib.util.spec_from_file_location("quality_privacy", SCRIPT)
qp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(qp)

FILES = {
    "monthly_sales_reporting.csv": ("month",),
    "country_sales_report.csv": ("shipping_country",),
    "category_sales_report.csv": ("category",),
    "category_sales_per_country.csv": ("shipping_country", "category"),
}


class CheckerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.pub = self.root / "published"
        self.pub.mkdir()
        self.validation = self.root / "cell_counts.csv"
        self._create_fixture()

    def _write(self, path, headers, rows):
        with path.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=headers, lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)

    def _create_fixture(self, hidden=()):
        dimensions = ["month", "shipping_country", "category"]
        candidate = []
        # Two countries, two categories: sufficient cells for exact-one and
        # complementary suppression tests. Every candidate count is private.
        for country in ("FR", "BE"):
            for category in ("Books", "Home"):
                count = 5 if (country, category) in hidden else 12
                candidate.append({"report": "category_sales_per_country",
                                  "shipping_country": country, "category": category,
                                  "distinct_customer_count": count})
        for country in ("FR", "BE"):
            candidate.append({"report": "country_sales_report", "shipping_country": country,
                              "distinct_customer_count": 24})
        for category in ("Books", "Home"):
            candidate.append({"report": "category_sales_report", "category": category,
                              "distinct_customer_count": 24})
        candidate.append({"report": "monthly_sales_reporting", "month": "2025-01",
                          "distinct_customer_count": 12})
        # Populate the union header; blank dimension fields not used for each report.
        self._write(self.validation, ["report", "month", "shipping_country", "category", "distinct_customer_count"], candidate)
        for filename, dims in FILES.items():
            rows = []
            if filename == "monthly_sales_reporting.csv":
                rows = [{"month": "2025-01", "order_count": 12, "sales_amount_eur": "40.00"}]
            elif filename == "country_sales_report.csv":
                fr_hidden = sum(1 for country, _ in hidden if country == "FR")
                countries = ["BE"] + (["FR"] if fr_hidden < 2 else [])
                rows = [{"shipping_country": c, "order_count": 24, "sales_amount_eur": "100.00"}
                        for c in countries]
            elif filename == "category_sales_report.csv":
                # Keep this alternate marginal empty so the unit test isolates the
                # country-parent complementary-suppression rule.
                rows = []
            elif filename == "category_sales_per_country.csv":
                rows = []
                for country in ("FR", "BE"):
                    for category in ("Books", "Home"):
                        if (country, category) not in hidden:
                            rows.append({"shipping_country": country, "category": category,
                                         "order_count": 12, "sales_amount_eur": "50.00"})
            self._write(self.pub / filename, list(dims) + ["order_count", "sales_amount_eur"], rows)

    def run_check(self):
        return qp.validate(self.pub, self.validation, k=10)

    def test_clean_fixture_passes(self):
        result = self.run_check()
        self.assertEqual(result["decision"], "GO", result["issues"])
        self.assertEqual(result["counts"]["recoverable_groups"], 0)

    def test_exactly_one_suppressed_child_is_recoverable(self):
        self._create_fixture(hidden={("FR", "Books")})
        result = self.run_check()
        self.assertEqual(result["decision"], "NO-GO")
        self.assertGreaterEqual(result["counts"]["recoverable_groups"], 1)
        self.assertIn("differencing", {issue["check"] for issue in result["issues"]})

    def test_two_complementarily_suppressed_children_do_not_trigger_exact_one_rule(self):
        self._create_fixture(hidden={("FR", "Books"), ("FR", "Home")})
        result = self.run_check()
        self.assertEqual(result["counts"]["recoverable_groups"], 0)
        self.assertNotIn("differencing", {issue["check"] for issue in result["issues"]})

    def test_extra_file_fails_closed(self):
        (self.pub / "unexpected.txt").write_text("x", encoding="utf-8")
        result = self.run_check()
        self.assertEqual(result["decision"], "NO-GO")
        self.assertIn("published_files", {issue["check"] for issue in result["issues"]})

    def test_forbidden_column_fails(self):
        path = self.pub / "country_sales_report.csv"
        self._write(path, ["shipping_country", "order_count", "sales_amount_eur", "customer_id"],
                    [{"shipping_country": "FR", "order_count": 24, "sales_amount_eur": "100.00", "customer_id": "x"},
                     {"shipping_country": "BE", "order_count": 24, "sales_amount_eur": "100.00", "customer_id": "y"}])
        result = self.run_check()
        self.assertEqual(result["decision"], "NO-GO")
        self.assertIn("schema", {issue["check"] for issue in result["issues"]})

    def test_k_below_ten_fails(self):
        rows = []
        with self.validation.open(encoding="utf-8", newline="") as stream:
            rows = list(csv.DictReader(stream))
        for row in rows:
            if row["report"] == "country_sales_report" and row["shipping_country"] == "FR":
                row["distinct_customer_count"] = "9"
        self._write(self.validation, list(rows[0]), rows)
        result = self.run_check()
        self.assertEqual(result["decision"], "NO-GO")
        self.assertGreaterEqual(result["counts"]["k_failures"], 1)

    def test_invalid_month_negative_metric_duplicate_and_missing_private_count(self):
        path = self.pub / "monthly_sales_reporting.csv"
        row = {"month": "2026-13", "shipping_country": "FR", "category": "Books",
               "order_count": "-1", "sales_amount_eur": "40"}
        self._write(path, ["month", "shipping_country", "category", "order_count", "sales_amount_eur"], [row, row])
        # Drop the monthly validation row, testing absent counts as well.
        with self.validation.open(encoding="utf-8", newline="") as stream:
            rows = [r for r in csv.DictReader(stream) if r["report"] != "monthly_sales_reporting"]
        self._write(self.validation, list(rows[0]), rows)
        result = self.run_check()
        checks = {issue["check"] for issue in result["issues"]}
        self.assertTrue({"month", "numeric", "duplicate_key", "k_threshold"}.issubset(checks), checks)


if __name__ == "__main__":
    unittest.main()
