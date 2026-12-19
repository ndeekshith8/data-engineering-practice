"""Day 19 data quality checks for required fields and numeric values."""

from day18_monitoring import validate_quantity


def quality_check(rows):
    valid, invalid = [], []
    for index, row in enumerate(rows, start=1):
        missing = [field for field in ("order_id", "customer_id", "product", "quantity") if not str(row.get(field, "")).strip()]
        quantity_ok, quantity_reason = validate_quantity(row.get("quantity"))
        reasons = []
        if missing:
            reasons.append("missing_required_fields: " + ", ".join(missing))
        if not quantity_ok:
            reasons.append(quantity_reason)
        if reasons:
            invalid.append({**row, "record_number": index, "quality_issues": "; ".join(reasons)})
        else:
            valid.append(row)
    return valid, invalid
