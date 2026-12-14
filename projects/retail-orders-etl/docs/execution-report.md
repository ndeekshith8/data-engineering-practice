# Retail Orders ETL Execution Report

**Run date:** 15 December 2026

## Pipeline result

| Metric | Result |
|---|---:|
| Input records | 10 |
| Valid records | 7 |
| Rejected records | 2 |
| Duplicate records removed | 1 |
| Process exit code | 0 |

## Unit tests

**Result: 12 passed, 0 failed.**

Coverage includes valid record retention, duplicate handling, cancelled orders, zero and negative amounts, non-finite amounts, non-numeric amounts, missing required fields, invalid-first-row handling, decimal aggregation, output file generation, missing CSV columns, and missing input-file handling.

## Gold output

| Category | Orders | Revenue |
|---|---:|---:|
| Books | 2 | 550.00 |
| Electronics | 3 | 4300.00 |
| Home | 2 | 1300.00 |

## Generated files

- `bronze_orders.csv`
- `silver_orders.csv`
- `rejected_orders.csv`
- `gold_sales_by_category.csv`
- `data_quality_report.csv`

The code and tests were executed locally against the included synthetic dataset. The generated CSV files are committed in `output/`.
