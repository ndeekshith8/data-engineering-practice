"""Small local ETL workflow used to practise Days 16-20."""

import csv
import json
import logging
from collections import Counter
from decimal import Decimal, InvalidOperation
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = PROJECT_ROOT / "data" / "input" / "orders.csv"
DEFAULT_OUTPUT = PROJECT_ROOT / "data" / "output"
REQUIRED_COLUMNS = ("order_id", "order_date", "customer_id", "product", "quantity", "unit_price", "status")


def read_orders(path=DEFAULT_INPUT):
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"Input file not found: {path}")
    with path.open("r", newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise ValueError("CSV must contain a header row")
        missing = [name for name in REQUIRED_COLUMNS if name not in reader.fieldnames]
        if missing:
            raise ValueError(f"Missing required columns: {', '.join(missing)}")
        return list(reader)


def validate_and_deduplicate(rows):
    valid, rejected = [], []
    seen_ids = set()
    duplicates = 0
    reasons = Counter()
    for line_number, source in enumerate(rows, start=2):
        row = {key: (value or "").strip() for key, value in source.items()}
        missing = [field for field in REQUIRED_COLUMNS if not row.get(field)]
        reason = None
        quantity = None
        price = None
        if missing:
            reason = "missing_required_fields: " + ", ".join(missing)
        else:
            try:
                quantity = int(row["quantity"])
                price = Decimal(row["unit_price"])
                if quantity <= 0:
                    reason = "quantity_must_be_positive"
                elif not price.is_finite() or price <= 0:
                    reason = "unit_price_must_be_positive_and_finite"
            except (ValueError, InvalidOperation):
                reason = "invalid_quantity_or_unit_price"
        if reason is None and row["status"].lower() != "completed":
            reason = "order_not_completed"
        if reason:
            rejected.append({**row, "source_line": line_number, "reject_reason": reason})
            reasons[reason] += 1
            continue
        if row["order_id"] in seen_ids:
            duplicates += 1
            continue
        seen_ids.add(row["order_id"])
        row["quantity"] = str(quantity)
        row["unit_price"] = f"{price:.2f}"
        row["status"] = row["status"].lower()
        valid.append(row)
    return valid, rejected, duplicates, reasons


def aggregate_sales(valid_rows):
    totals = {}
    for row in valid_rows:
        product = row["product"]
        if product not in totals:
            totals[product] = {"order_count": 0, "units_sold": 0, "revenue": Decimal("0.00")}
        totals[product]["order_count"] += 1
        totals[product]["units_sold"] += int(row["quantity"])
        totals[product]["revenue"] += Decimal(row["unit_price"]) * int(row["quantity"])
    return [
        {"product": name, "order_count": values["order_count"], "units_sold": values["units_sold"], "revenue": f"{values['revenue']:.2f}"}
        for name, values in sorted(totals.items())
    ]


def write_csv(path, rows, fields):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def run_pipeline(input_path=DEFAULT_INPUT, output_dir=DEFAULT_OUTPUT):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s", force=True)
    logging.info("Pipeline started")
    raw = read_orders(input_path)
    valid, rejected, duplicates, reasons = validate_and_deduplicate(raw)
    gold = aggregate_sales(valid)
    write_csv(output_dir / "bronze_orders.csv", raw, list(raw[0]) if raw else list(REQUIRED_COLUMNS))
    write_csv(output_dir / "silver_orders.csv", valid, list(REQUIRED_COLUMNS))
    write_csv(output_dir / "rejected_orders.csv", rejected, [*REQUIRED_COLUMNS, "source_line", "reject_reason"])
    write_csv(output_dir / "gold_sales_by_product.csv", gold, ["product", "order_count", "units_sold", "revenue"])
    report = {
        "input_records": len(raw), "valid_records": len(valid), "invalid_records": len(rejected),
        "duplicate_records": duplicates, "rejection_reasons": dict(sorted(reasons.items()))
    }
    (output_dir / "data_quality_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    logging.info("Pipeline completed: %s valid, %s rejected, %s duplicates", len(valid), len(rejected), duplicates)
    return report


if __name__ == "__main__":
    run_pipeline()
