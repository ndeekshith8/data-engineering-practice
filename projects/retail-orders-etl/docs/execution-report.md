# ETL Execution Report

**Run date:** 13 December 2026

## Pipeline result

- Input records: 10
- Valid records: 7
- Rejected records: 2
- Duplicate records removed: 1
- Pipeline exit code: 0

## Unit tests

| Test | Result |
|---|---|
| Duplicate order removal | PASS |
| Cancelled order rejection | PASS |
| Non-positive amount rejection | PASS |
| Valid order retention | PASS |

**Result:** 4 tests passed, 0 failed.

## Gold output

| Category | Order count | Revenue |
|---|---:|---:|
| Books | 2 | 550.00 |
| Electronics | 3 | 4300.00 |
| Home | 2 | 1300.00 |

## Generated files

- `bronze_orders.csv`
- `silver_orders.csv`
- `gold_sales_by_category.csv`
- `data_quality_report.csv`

The pipeline and unit tests were run against the project source files. The sample data is synthetic.
