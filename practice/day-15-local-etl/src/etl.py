"""Small local ETL exercise: read orders, remove duplicate IDs, and write clean data."""

import csv
from math import isfinite
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT_PATH = ROOT / "data" / "orders.csv"
OUTPUT_PATH = ROOT / "output" / "clean_orders.csv"
REQUIRED_COLUMNS = ("order_id", "customer", "product", "amount")


def extract(path=INPUT_PATH):
    if not path.exists():
        raise FileNotFoundError(f"Orders file not found: {path}")
    with path.open("r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames is None:
            raise ValueError("Orders CSV must contain a header")
        missing = [name for name in REQUIRED_COLUMNS if name not in reader.fieldnames]
        if missing:
            raise ValueError(f"Missing required columns: {', '.join(missing)}")
        return list(reader)


def transform(rows):
    cleaned = []
    seen_ids = set()
    for line_number, row in enumerate(rows, start=2):
        normalized = {key: (value or "").strip() for key, value in row.items()}
        if any(not normalized.get(column) for column in REQUIRED_COLUMNS):
            continue
        try:
            amount = float(normalized["amount"])
        except ValueError:
            continue
        if not isfinite(amount) or amount <= 0 or normalized["order_id"] in seen_ids:
            continue
        seen_ids.add(normalized["order_id"])
        normalized["amount"] = f"{amount:.2f}"
        cleaned.append(normalized)
    return cleaned


def load(rows, path=OUTPUT_PATH):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(REQUIRED_COLUMNS))
        writer.writeheader()
        writer.writerows(rows)


def run(input_path=INPUT_PATH, output_path=OUTPUT_PATH):
    raw_rows = extract(input_path)
    clean_rows = transform(raw_rows)
    load(clean_rows, output_path)
    print(f"Raw records: {len(raw_rows)}")
    print(f"Clean records: {len(clean_rows)}")
    print("ETL completed!")
    return len(raw_rows), len(clean_rows)


if __name__ == "__main__":
    run()
