import sys
import tempfile
import unittest
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))
from etl import extract, run, transform


class Day15ETLTests(unittest.TestCase):
    def test_duplicate_order_id_is_removed(self):
        row = {"order_id": "1", "customer": "A", "product": "Book", "amount": "10"}
        self.assertEqual(len(transform([row, row])), 1)

    def test_non_positive_and_invalid_amounts_are_removed(self):
        rows = [
            {"order_id": "1", "customer": "A", "product": "Book", "amount": "0"},
            {"order_id": "2", "customer": "B", "product": "Pen", "amount": "bad"},
            {"order_id": "3", "customer": "C", "product": "Cup", "amount": "NaN"},
            {"order_id": "4", "customer": "D", "product": "Plate", "amount": "Infinity"},
        ]
        self.assertEqual(transform(rows), [])

    def test_valid_amount_is_formatted(self):
        row = {"order_id": "3", "customer": "C", "product": "Bag", "amount": "15"}
        self.assertEqual(transform([row])[0]["amount"], "15.00")

    def test_extract_reports_missing_file(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            with self.assertRaises(FileNotFoundError):
                extract(Path(temp_dir) / "missing.csv")

    def test_run_creates_clean_output(self):
        project = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir) / "clean_orders.csv"
            raw_count, clean_count = run(project / "data" / "orders.csv", output)
            self.assertEqual((raw_count, clean_count), (6, 5))
            self.assertTrue(output.exists())


if __name__ == "__main__":
    unittest.main()
