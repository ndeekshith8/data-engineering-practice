"""Retail sales ETL pipeline built with the Python standard library."""

import csv
import logging
from collections import defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = PROJECT_ROOT / "data" / "input" / "orders.csv"
DEFAULT_OUTPUT = PROJECT_ROOT / "data" / "output"

REQUIRED_COLUMNS = (
    "order_id", "order_date", "customer_id", "product",
    "category", "quantity", "unit_price", "status",
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger("retail_etl")


def read_orders(input_path=DEFAULT_INPUT):
    """Read raw orders and validate the CSV header."""
    input_path = Path(input_path)
    if not input_path.is_file():
        raise FileNotFoundError(f"Input file not found: {input_path}")

    with input_path.open("r", newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise ValueError("Input CSV is empty or has no header.")
        missing = [name for name in REQUIRED_COLUMNS if name not in reader.fieldnames]
        if missing:
            raise ValueError(f"Missing required columns: {', '.join(missing)}")
        rows = []
        for row in reader:
            rows.append({
                key: (value or "").strip()
                for key, value in row.items()
                if key is not None
            })
        return rows


def validate_and_transform(rows):
    """Return clean records, rejected records, duplicate count and reason counts."""
    clean_rows = []
    rejected_rows = []
    seen_ids = set()
    duplicate_count = 0
    reason_counts = defaultdict(int)

    for line_number, source in enumerate(rows, start=2):
        row = {key: (value or "").strip() for key, value in source.items()}
        reason = ""

        missing = [column for column in REQUIRED_COLUMNS if not row.get(column)]
        if missing:
            reason = "missing_required_fields:" + ",".join(missing)

        if not reason:
            try:
                date.fromisoformat(row["order_date"])
            except ValueError:
                reason = "invalid_order_date"

        quantity = None
        unit_price = None
        if not reason:
            try:
                quantity = int(row["quantity"])
                unit_price = Decimal(row["unit_price"])
                if quantity <= 0:
                    reason = "quantity_must_be_positive"
                elif not unit_price.is_finite() or unit_price <= 0:
                    reason = "unit_price_must_be_positive_finite"
            except (ValueError, InvalidOperation):
                reason = "invalid_quantity_or_unit_price"

        if not reason and row["status"].lower() != "completed":
            reason = "order_not_completed"

        if reason:
            rejected_rows.append({
                **row,
                "source_line": line_number,
                "reject_reason": reason,
            })
            reason_counts[reason] += 1
            continue

        order_id = row["order_id"]
        if order_id in seen_ids:
            duplicate_count += 1
            continue

        seen_ids.add(order_id)
        row["order_date"] = date.fromisoformat(row["order_date"]).isoformat()
        row["quantity"] = str(quantity)
        row["unit_price"] = f"{unit_price:.2f}"
        row["status"] = "completed"
        row["line_total"] = f"{(Decimal(quantity) * unit_price):.2f}"
        clean_rows.append(row)

    return clean_rows, rejected_rows, duplicate_count, dict(reason_counts)


def aggregate_sales(clean_rows):
    """Aggregate completed sales by order date and product category."""
    totals = defaultdict(lambda: {"order_count": 0, "units_sold": 0, "revenue": Decimal("0.00")})
    for row in clean_rows:
        key = (row["order_date"], row["category"])
        totals[key]["order_count"] += 1
        totals[key]["units_sold"] += int(row["quantity"])
        totals[key]["revenue"] += Decimal(row["line_total"])

    output = []
    for (order_date, category), values in sorted(totals.items()):
        output.append({
            "order_date": order_date,
            "category": category,
            "order_count": values["order_count"],
            "units_sold": values["units_sold"],
            "revenue": f'{values["revenue"]:.2f}',
        })
    return output


def write_csv(path, rows, fieldnames):
    """Write a CSV file and create its parent directory if required."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def load_outputs(raw_rows, clean, rejected, duplicates, reason_counts, output_dir):
    """Write Bronze, Silver, Gold, rejected-record, and quality outputs."""
    output_dir = Path(output_dir)
    bronze_fields = list(raw_rows[0].keys()) if raw_rows else list(REQUIRED_COLUMNS)
    silver_fields = [*REQUIRED_COLUMNS, "line_total"]
    rejected_fields = [*REQUIRED_COLUMNS, "source_line", "reject_reason"]

    write_csv(output_dir / "bronze_orders.csv", raw_rows, bronze_fields)
    write_csv(output_dir / "silver_orders.csv", clean, silver_fields)
    write_csv(output_dir / "rejected_orders.csv", rejected, rejected_fields)

    gold_rows = aggregate_sales(clean)
    write_csv(
        output_dir / "gold_daily_category_sales.csv",
        gold_rows,
        ["order_date", "category", "order_count", "units_sold", "revenue"],
    )
    report = [{
        "input_records": len(raw_rows),
        "valid_records": len(clean),
        "rejected_records": len(rejected),
        "duplicate_records_removed": duplicates,
        "rejection_reasons": ";".join(
            f"{key}={value}" for key, value in sorted(reason_counts.items())
        ) or "none",
    }]
    write_csv(
        output_dir / "data_quality_report.csv",
        report,
        ["input_records", "valid_records", "rejected_records",
         "duplicate_records_removed", "rejection_reasons"],
    )
    return gold_rows


def run_pipeline(input_path=DEFAULT_INPUT, output_dir=DEFAULT_OUTPUT):
    """Run extract, transform, and load stages and return a run summary."""
    output_dir = Path(output_dir)
    logger.info("Pipeline started")
    raw_rows = read_orders(input_path)
    logger.info("Extracted %d records", len(raw_rows))

    clean, rejected, duplicates, reason_counts = validate_and_transform(raw_rows)
    logger.info(
        "Transformation completed: %d valid, %d rejected, %d duplicates",
        len(clean), len(rejected), duplicates,
    )
    gold_rows = load_outputs(raw_rows, clean, rejected, duplicates, reason_counts, output_dir)
    logger.info("Pipeline completed successfully")

    return {
        "input_records": len(raw_rows),
        "valid_records": len(clean),
        "rejected_records": len(rejected),
        "duplicate_records_removed": duplicates,
        "gold_records": len(gold_rows),
        "output_directory": str(output_dir),
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run_pipeline(), indent=2))
