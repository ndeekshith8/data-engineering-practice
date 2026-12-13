import sys
import unittest
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))
from pipeline import transform


class PipelineTests(unittest.TestCase):
    def test_duplicate_is_removed(self):
        row = {"order_id":"1", "category":"Books", "amount":"10", "status":"completed"}
        valid, rejected, duplicates = transform([row, row])
        self.assertEqual(len(valid), 1)
        self.assertEqual(duplicates, 1)

    def test_cancelled_order_is_rejected(self):
        row = {"order_id":"2", "category":"Books", "amount":"10", "status":"cancelled"}
        valid, rejected, duplicates = transform([row])
        self.assertEqual(valid, [])
        self.assertEqual(len(rejected), 1)

    def test_non_positive_amount_is_rejected(self):
        row = {"order_id":"3", "category":"Home", "amount":"0", "status":"completed"}
        valid, rejected, duplicates = transform([row])
        self.assertEqual(valid, [])
        self.assertEqual(len(rejected), 1)

    def test_valid_order_is_kept(self):
        row = {"order_id":"4", "category":"Home", "amount":"12.5", "status":"completed"}
        valid, rejected, duplicates = transform([row])
        self.assertEqual(len(valid), 1)
        self.assertEqual(valid[0]["amount"], "12.50")


if __name__ == "__main__":
    unittest.main()
