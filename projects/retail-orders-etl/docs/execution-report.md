# Retail Orders ETL — Execution Report

**Tested:** 2026-12-13  
**Source:** The committed `pipeline.py`, `test_pipeline.py`, and `raw_orders.csv` files fetched from this repository's default branch.  
**Runtime:** Python 3

## Execution

Command:

```bash
python src/pipeline.py
```

Result:

```text
ETL complete: 10 input, 7 valid, 2 rejected, 1 duplicates removed
```

Exit code: `0`.

## Unit tests

Command:

```bash
python -m unittest discover -s tests -v
```

Result:

- `test_cancelled_order_is_rejected` — PASS
- `test_duplicate_is_removed` — PASS
- `test_non_positive_amount_is_rejected` — PASS
- `test_valid_order_is_kept` — PASS

**4 tests passed; 0 failed.** Test process exit code: `0`.

## Generated output checks

| Output | Verified result |
|---|---|
| `bronze_orders.csv` | Preserved all 10 input rows |
| `silver_orders.csv` | 7 valid completed orders |
| `gold_sales_by_category.csv` | Aggregated category revenue and order counts |
| `data_quality_report.csv` | 10 input, 7 valid, 2 rejected, 1 duplicate removed |

### Gold aggregation

| Category | Orders | Revenue |
|---|---:|---:|
| Books | 2 | 550.00 |
| Electronics | 3 | 4300.00 |
| Home | 2 | 1300.00 |

## Scope and limitations

The pipeline and tests were executed against the exact source files fetched from the repository. The generated CSV outputs were inspected locally. This report does not claim that GitHub Actions or a remote production environment ran the code. The dataset is synthetic.
