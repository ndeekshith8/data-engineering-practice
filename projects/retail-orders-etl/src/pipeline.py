"""Batch ETL pipeline for retail orders using only the Python standard library."""

import csv
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "raw_orders.csv"
OUTPUT_DIR = ROOT / "output"
REQUIRED_COLUMNS = ("order_id", "order_date", "customer_id", "category", "amount", "status")


def read_rows(path=DATA_PATH):
    """Read CSV rows and fail clearly when the file or required columns are missing."""
    if not path.exists():
        raise FileNotFoundError(f"Input dataset not found: {path}")
    with path.open("r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames is None:
            raise ValueError("Input CSV is empty or has no header row")
        missing = [column for column in REQUIRED_COLUMNS if column not in reader.fieldnames]
        if missing:
            raise ValueError(f"Missing required columns: {', '.join(missing)}")
        return list(reader)


def transform(rows):
    """Validate records, reject invalid rows, and retain the first valid order ID."""
    valid, rejected = [], []
    seen_order_ids = set()
    duplicate_count = 0
    rejection_counts = Counter()

    for line_number, source_row in enumerate(rows, start=2):
        row = {key: (value or "").strip() for key, value in source_row.items() if key is not None}
        order_id = row.get("order_id", "")
        reason = None

        missing_fields = [field for field in REQUIRED_COLUMNS if not row.get(field, "")]
        if missing_fields:
            reason = "missing_required_fields: " + ", ".join(missing_fields)

        amount = None
        if reason is None:
            try:
                amount = Decimal(row["amount"])
                if not amount.is_finite() or amount <= 0:
                    reason = "amount_must_be_a_positive_finite_number"
            except InvalidOperation:
                reason = "invalid_amount"

        if reason is None and row["status"].lower() != "completed":
            reason = "order_not_completed"

        if reason is not None:
            rejected.append({**row, "source_line": line_number, "reject_reason": reason})
            rejection_counts[reason] += 1
            continue

        if order_id in seen_order_ids:
            duplicate_count += 1
            continue

        seen_order_ids.add(order_id)
        row["status"] = row["status"].lower()
        row["amount"] = f"{amount:.2f}"
        valid.append(row)

    return valid, rejected, duplicate_count, rejection_counts


def write_csv(path, rows, fieldnames):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def build_gold_rows(valid_rows):
    totals = defaultdict(lambda: {"order_count": 0, "revenue": Decimal("0.00")})
    for row in valid_rows:
        category = row["category"]
        totals[category]["order_count"] += 1
        totals[category]["revenue"] += Decimal(row["amount"])
    return [
        {"category": category, "order_count": values["order_count"], "revenue": f"{values['revenue']:.2f}"}
        for category, values in sorted(totals.items())
    ]


def run(input_path=DATA_PATH, output_dir=OUTPUT_DIR):
    raw_rows = read_rows(input_path)
    valid, rejected, duplicates, rejection_counts = transform(raw_rows)

    write_csv(output_dir / "bronze_orders.csv", raw_rows, list(raw_rows[0].keys()) if raw_rows else list(REQUIRED_COLUMNS))
    write_csv(output_dir / "silver_orders.csv", valid, list(REQUIRED_COLUMNS))
    write_csv(output_dir / "rejected_orders.csv", rejected, [*REQUIRED_COLUMNS, "source_line", "reject_reason"])
    gold_rows = build_gold_rows(valid)
    write_csv(output_dir / "gold_sales_by_category.csv", gold_rows, ["category", "order_count", "revenue"])

    report = [{
        "input_rows": len(raw_rows),
        "valid_rows": len(valid),
        "rejected_rows": len(rejected),
        "duplicates_removed": duplicates,
        "rejection_reasons": "; ".join(f"{key}={value}" for key, value in sorted(rejection_counts.items())) or "none",
    }]
    write_csv(output_dir / "data_quality_report.csv", report, list(report[0].keys()))

    summary = {
        "input_rows": len(raw_rows),
        "valid_rows": len(valid),
        "rejected_rows": len(rejected),
        "duplicates_removed": duplicates,
        "gold_rows": gold_rows,
    }
    print(
        "ETL complete: "
        f"{summary['input_rows']} input, {summary['valid_rows']} valid, "
        f"{summary['rejected_rows']} rejected, {summary['duplicates_removed']} duplicates removed"
    )
    return summary


if __name__ == "__main__":
    run()
