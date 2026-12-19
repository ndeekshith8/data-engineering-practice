"""Dependency-ordered local workflow simulation for Day 16."""

from pipeline import read_orders, validate_and_deduplicate, aggregate_sales


def run_workflow(input_path):
    events = ["extract_orders"]
    raw = read_orders(input_path)
    events.append("validate_orders")
    valid, rejected, duplicates, _ = validate_and_deduplicate(raw)
    events.append("aggregate_sales")
    gold = aggregate_sales(valid)
    events.append("workflow_completed")
    return {"events": events, "input_count": len(raw), "valid_count": len(valid),
            "rejected_count": len(rejected), "duplicate_count": duplicates, "gold": gold}


if __name__ == "__main__":
    import json
    from pathlib import Path
    default_input = Path(__file__).resolve().parents[1] / "data" / "input" / "orders.csv"
    print(json.dumps(run_workflow(default_input), indent=2))
