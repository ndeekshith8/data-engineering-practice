import csv
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "raw_orders.csv"
OUT = ROOT / "output"


def read_rows(path=DATA):
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def transform(rows):
    seen = set()
    valid = []
    rejected = []
    duplicates = 0
    for row in rows:
        order_id = row.get("order_id", "").strip()
        if order_id in seen:
            duplicates += 1
            continue
        seen.add(order_id)
        try:
            amount = float(row.get("amount", ""))
        except (TypeError, ValueError):
            rejected.append({**row, "reject_reason": "invalid_amount"})
            continue
        if not order_id or not row.get("category", "").strip() or amount <= 0 or row.get("status") != "completed":
            rejected.append({**row, "reject_reason": "failed_validation_or_not_completed"})
            continue
        valid.append({**row, "amount": f"{amount:.2f}"})
    return valid, rejected, duplicates


def write_csv(path, rows, fieldnames):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def run():
    raw = read_rows()
    valid, rejected, duplicates = transform(raw)
    bronze_fields = list(raw[0].keys()) if raw else []
    write_csv(OUT / "bronze_orders.csv", raw, bronze_fields)
    silver_fields = ["order_id", "order_date", "customer_id", "category", "amount", "status"]
    write_csv(OUT / "silver_orders.csv", valid, silver_fields)
    gold = defaultdict(lambda: {"order_count": 0, "revenue": 0.0})
    for row in valid:
        gold[row["category"]]["order_count"] += 1
        gold[row["category"]]["revenue"] += float(row["amount"])
    gold_rows = [{"category": k, "order_count": v["order_count"], "revenue": f"{v['revenue']:.2f}"} for k, v in sorted(gold.items())]
    write_csv(OUT / "gold_sales_by_category.csv", gold_rows, ["category", "order_count", "revenue"])
    report = [{"input_rows": len(raw), "valid_rows": len(valid), "rejected_rows": len(rejected), "duplicates_removed": duplicates}]
    write_csv(OUT / "data_quality_report.csv", report, list(report[0].keys()))
    print(f"ETL complete: {len(raw)} input, {len(valid)} valid, {len(rejected)} rejected, {duplicates} duplicates removed")


if __name__ == "__main__":
    run()
