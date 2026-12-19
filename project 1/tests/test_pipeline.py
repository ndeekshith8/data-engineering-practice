import sys
import tempfile
import unittest
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))

from pipeline import aggregate_sales, run_pipeline, validate_and_transform
from workflow import run_workflow


class RetailPipelineTests(unittest.TestCase):
    def sample(self, **changes):
        row = {
            "order_id": "O-1", "order_date": "2026-12-01",
            "customer_id": "C-1", "product": "Keyboard",
            "category": "Accessories", "quantity": "2",
            "unit_price": "750.00", "status": "completed",
        }
        row.update(changes)
        return row

    def test_valid_record_is_normalized(self):
        clean, rejected, duplicates, _ = validate_and_transform([self.sample(unit_price="750")])
        self.assertEqual(len(clean), 1)
        self.assertEqual(clean[0]["line_total"], "1500.00")
        self.assertEqual(rejected, [])
        self.assertEqual(duplicates, 0)

    def test_duplicate_order_is_removed(self):
        row = self.sample()
        clean, rejected, duplicates, _ = validate_and_transform([row, row])
        self.assertEqual(len(clean), 1)
        self.assertEqual(duplicates, 1)

    def test_missing_customer_is_rejected(self):
        clean, rejected, _, _ = validate_and_transform([self.sample(customer_id="")])
        self.assertEqual(clean, [])
        self.assertIn("missing_required_fields", rejected[0]["reject_reason"])

    def test_non_positive_quantity_is_rejected(self):
        for quantity in ("0", "-2"):
            with self.subTest(quantity=quantity):
                clean, rejected, _, _ = validate_and_transform([self.sample(quantity=quantity)])
                self.assertEqual(clean, [])
                self.assertEqual(len(rejected), 1)

    def test_invalid_quantity_is_rejected(self):
        clean, rejected, _, _ = validate_and_transform([self.sample(quantity="abc")])
        self.assertEqual(clean, [])
        self.assertEqual(rejected[0]["reject_reason"], "invalid_quantity_or_unit_price")

    def test_invalid_date_is_rejected(self):
        clean, rejected, _, _ = validate_and_transform([self.sample(order_date="2026-14-45")])
        self.assertEqual(clean, [])
        self.assertEqual(rejected[0]["reject_reason"], "invalid_order_date")

    def test_cancelled_order_is_rejected(self):
        clean, rejected, _, _ = validate_and_transform([self.sample(status="cancelled")])
        self.assertEqual(clean, [])
        self.assertEqual(rejected[0]["reject_reason"], "order_not_completed")

    def test_aggregation_calculates_revenue(self):
        rows = [
            self.sample(order_id="O-1", quantity="2", unit_price="10.00"),
            self.sample(order_id="O-2", quantity="1", unit_price="5.00"),
        ]
        clean, _, _, _ = validate_and_transform(rows)
        result = aggregate_sales(clean)
        self.assertEqual(result[0]["order_count"], 2)
        self.assertEqual(result[0]["units_sold"], 3)
        self.assertEqual(result[0]["revenue"], "25.00")

    def test_pipeline_writes_expected_files_and_counts(self):
        project = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp) / "output"
            result = run_pipeline(project / "data" / "input" / "orders.csv", out)
            expected = {
                "bronze_orders.csv", "silver_orders.csv", "rejected_orders.csv",
                "gold_daily_category_sales.csv", "data_quality_report.csv",
            }
            self.assertEqual({p.name for p in out.iterdir()}, expected)
            self.assertEqual(result["input_records"], 12)
            self.assertEqual(result["valid_records"], 8)
            self.assertEqual(result["rejected_records"], 3)
            self.assertEqual(result["duplicate_records_removed"], 1)

    def test_workflow_completes_all_tasks(self):
        project = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as temp:
            result = run_workflow(
                project / "data" / "input" / "orders.csv",
                Path(temp) / "workflow_output",
            )
            self.assertEqual(set(result["task_status"].values()), {"SUCCESS"})
            self.assertEqual(result["pipeline_summary"]["valid_records"], 8)


if __name__ == "__main__":
    unittest.main()
