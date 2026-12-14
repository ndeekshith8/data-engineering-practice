import sys
import tempfile
import unittest
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))
from pipeline import build_gold_rows, read_rows, run, transform


class TransformTests(unittest.TestCase):
    def row(self, **updates):
        data = {
            "order_id": "A1", "order_date": "2026-12-01", "customer_id": "C1",
            "category": "Books", "amount": "10.00", "status": "completed",
        }
        data.update(updates)
        return data

    def test_valid_order_is_kept_and_amount_is_normalized(self):
        valid, rejected, duplicates, reasons = transform([self.row(amount="10")])
        self.assertEqual(len(valid), 1)
        self.assertEqual(valid[0]["amount"], "10.00")
        self.assertEqual(rejected, [])
        self.assertEqual(duplicates, 0)

    def test_duplicate_valid_order_is_removed(self):
        row = self.row()
        valid, rejected, duplicates, _ = transform([row, row])
        self.assertEqual(len(valid), 1)
        self.assertEqual(duplicates, 1)

    def test_cancelled_order_is_rejected(self):
        valid, rejected, _, reasons = transform([self.row(status="cancelled")])
        self.assertEqual(valid, [])
        self.assertEqual(rejected[0]["reject_reason"], "order_not_completed")

    def test_zero_and_negative_amounts_are_rejected(self):
        for amount in ("0", "-1"):
            with self.subTest(amount=amount):
                valid, rejected, _, _ = transform([self.row(amount=amount)])
                self.assertEqual(valid, [])
                self.assertEqual(len(rejected), 1)

    def test_non_finite_amount_is_rejected(self):
        for amount in ("NaN", "Infinity"):
            with self.subTest(amount=amount):
                valid, rejected, _, _ = transform([self.row(amount=amount)])
                self.assertEqual(valid, [])
                self.assertEqual(len(rejected), 1)

    def test_non_numeric_amount_is_rejected(self):
        valid, rejected, _, reasons = transform([self.row(amount="abc")])
        self.assertEqual(valid, [])
        self.assertEqual(rejected[0]["reject_reason"], "invalid_amount")

    def test_missing_required_field_is_rejected(self):
        valid, rejected, _, reasons = transform([self.row(customer_id=" ")])
        self.assertEqual(valid, [])
        self.assertIn("customer_id", rejected[0]["reject_reason"])

    def test_invalid_first_row_does_not_block_later_valid_duplicate_id(self):
        invalid = self.row(amount="bad")
        valid = self.row(amount="25")
        accepted, rejected, duplicates, _ = transform([invalid, valid])
        self.assertEqual(len(rejected), 1)
        self.assertEqual(len(accepted), 1)
        self.assertEqual(duplicates, 0)

    def test_gold_aggregation_uses_decimal_totals(self):
        rows = [self.row(order_id="1", amount="0.10"), self.row(order_id="2", amount="0.20")]
        valid, _, _, _ = transform(rows)
        gold = build_gold_rows(valid)
        self.assertEqual(gold[0]["revenue"], "0.30")
        self.assertEqual(gold[0]["order_count"], 2)


class PipelineIntegrationTests(unittest.TestCase):
    def test_run_writes_all_output_files(self):
        project = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir) / "output"
            result = run(project / "data" / "raw_orders.csv", output)
            expected = {
                "bronze_orders.csv", "silver_orders.csv", "rejected_orders.csv",
                "gold_sales_by_category.csv", "data_quality_report.csv",
            }
            self.assertEqual({p.name for p in output.iterdir()}, expected)
            self.assertEqual(result["input_rows"], 10)
            self.assertEqual(result["valid_rows"], 7)
            self.assertEqual(result["rejected_rows"], 2)
            self.assertEqual(result["duplicates_removed"], 1)

    def test_missing_required_csv_column_raises_clear_error(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            bad_csv = Path(temp_dir) / "bad.csv"
            bad_csv.write_text("order_id,amount
1,10
", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Missing required columns"):
                read_rows(bad_csv)

    def test_missing_input_file_raises_clear_error(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            with self.assertRaises(FileNotFoundError):
                read_rows(Path(temp_dir) / "missing.csv")


if __name__ == "__main__":
    unittest.main()
