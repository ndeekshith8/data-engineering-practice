import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from pipeline import aggregate_sales, read_orders, run_pipeline, validate_and_deduplicate
from workflow import run_workflow
from day18_monitoring import count_duplicate_ids, validate_quantity
from day19_quality import quality_check


class PipelineTests(unittest.TestCase):
    def test_sample_pipeline_outputs_and_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = run_pipeline(ROOT / "data/input/orders.csv", Path(tmp))
            self.assertEqual(result["input_records"], 7)
            self.assertEqual(result["valid_records"], 3)
            self.assertEqual(result["invalid_records"], 3)
            self.assertEqual(result["duplicate_records"], 1)
            self.assertTrue((Path(tmp) / "gold_sales_by_product.csv").exists())
            saved = json.loads((Path(tmp) / "data_quality_report.json").read_text())
            self.assertEqual(saved, result)

    def test_missing_input_fails_clearly(self):
        with self.assertRaises(FileNotFoundError):
            read_orders(ROOT / "data/input/not_here.csv")

    def test_missing_columns_fails_clearly(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.csv"
            path.write_text("order_id,quantity\n1,2\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Missing required columns"):
                read_orders(path)

    def test_invalid_first_duplicate_does_not_block_valid_record(self):
        base = {"order_id":"X1", "order_date":"2026-12-19", "customer_id":"C1", "product":"Pen", "quantity":"-1", "unit_price":"10", "status":"completed"}
        corrected = {**base, "quantity":"1"}
        valid, rejected, duplicates, _ = validate_and_deduplicate([base, corrected])
        self.assertEqual(len(valid), 1)
        self.assertEqual(len(rejected), 1)
        self.assertEqual(duplicates, 0)

    def test_decimal_revenue(self):
        rows = [{"product":"Pen", "quantity":"3", "unit_price":"0.10"}]
        self.assertEqual(aggregate_sales(rows)[0]["revenue"], "0.30")

    def test_workflow_dependency_order(self):
        result = run_workflow(ROOT / "data/input/orders.csv")
        self.assertEqual(result["events"], ["extract_orders", "validate_orders", "aggregate_sales", "workflow_completed"])


class MonitoringAndQualityTests(unittest.TestCase):
    def test_quantity_validation_cases(self):
        for value in ("5", 5):
            self.assertTrue(validate_quantity(value)[0])
        for value in ("0", "-3", "abc", None):
            self.assertFalse(validate_quantity(value)[0])

    def test_duplicate_detection(self):
        unique_count, duplicates = count_duplicate_ids([101, 102, 101, 103, 102, 104])
        self.assertEqual(unique_count, 4)
        self.assertEqual(duplicates, [101, 102])

    def test_day19_quality_check(self):
        rows = [
            {"order_id":"101", "customer_id":"C1", "product":"Pen", "quantity":"2"},
            {"order_id":"102", "customer_id":"C2", "product":"Book", "quantity":"1"},
            {"order_id":"103", "customer_id":"", "product":"Bag", "quantity":"1"},
            {"order_id":"104", "customer_id":"C4", "product":"Lamp", "quantity":"-2"},
            {"order_id":"105", "customer_id":"C5", "product":"Cup", "quantity":"3"},
        ]
        valid, invalid = quality_check(rows)
        self.assertEqual(len(valid), 3)
        self.assertEqual(len(invalid), 2)
        self.assertIn("customer_id", invalid[0]["quality_issues"])
        self.assertIn("quantity_must_be_positive", invalid[1]["quality_issues"])


if __name__ == "__main__":
    unittest.main()
