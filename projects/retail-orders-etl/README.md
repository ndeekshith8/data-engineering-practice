# Retail Orders ETL

A local Python batch ETL project for processing retail order records.

## Objective

Read order data, validate records, remove duplicate valid order IDs, retain completed orders with positive amounts, and calculate sales by category.

## Pipeline

1. **Bronze:** Preserve the source records.
2. **Silver:** Validate required fields and amounts, reject non-completed orders, and remove duplicate valid order IDs.
3. **Gold:** Aggregate order counts and revenue by category.

Rejected records and a data quality report are also written to the output folder.

## Requirements

- Python 3.9 or later
- Python standard library only

## Run

From this folder:

```bash
python src/pipeline.py
python -m unittest discover -s tests -v
```

## Generated output

- `output/bronze_orders.csv`
- `output/silver_orders.csv`
- `output/rejected_orders.csv`
- `output/gold_sales_by_category.csv`
- `output/data_quality_report.csv`

## Verified sample result

The included dataset has 10 input records. The pipeline keeps 7 valid records, rejects 2 records, and removes 1 duplicate. The test suite contains 12 tests.

See `docs/execution-report.md` for the recorded execution result. The dataset is synthetic and the pipeline runs locally; it is not a Databricks deployment.
