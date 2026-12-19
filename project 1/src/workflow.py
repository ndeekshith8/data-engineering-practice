"""Local workflow runner showing task dependencies and status tracking."""

import logging
from pathlib import Path

from pipeline import load_outputs, read_orders, validate_and_transform

logger = logging.getLogger("retail_workflow")


def run_workflow(input_path, output_dir):
    """Run extract, transform, and load once, tracking each dependent task."""
    task_status = {
        "extract_orders": "PENDING",
        "transform_orders": "PENDING",
        "load_orders": "PENDING",
    }
    try:
        task_status["extract_orders"] = "RUNNING"
        raw_rows = read_orders(input_path)
        task_status["extract_orders"] = "SUCCESS"

        task_status["transform_orders"] = "RUNNING"
        clean, rejected, duplicates, reasons = validate_and_transform(raw_rows)
        task_status["transform_orders"] = "SUCCESS"

        task_status["load_orders"] = "RUNNING"
        gold_rows = load_outputs(raw_rows, clean, rejected, duplicates, reasons, output_dir)
        task_status["load_orders"] = "SUCCESS"

        summary = {
            "input_records": len(raw_rows),
            "valid_records": len(clean),
            "rejected_records": len(rejected),
            "duplicate_records_removed": duplicates,
            "gold_records": len(gold_rows),
            "output_directory": str(Path(output_dir)),
        }
        logger.info("Workflow completed: %s", task_status)
        return {"task_status": task_status, "pipeline_summary": summary}
    except Exception:
        for task, status in task_status.items():
            if status == "RUNNING":
                task_status[task] = "FAILED"
        logger.exception("Workflow failed: %s", task_status)
        raise


if __name__ == "__main__":
    import json
    root = Path(__file__).resolve().parents[1]
    result = run_workflow(root / "data" / "input" / "orders.csv", root / "data" / "output")
    print(json.dumps(result, indent=2))
