# Retail Orders ETL

A Python batch ETL project built as part of my Data Engineering practice.

## Objective

Process retail order records, validate the data, remove duplicate orders, and prepare sales summaries by category.

## Pipeline

1. **Bronze:** Store the source records without changing them.
2. **Silver:** Validate records, remove duplicate order IDs, and retain completed orders with positive amounts.
3. **Gold:** Calculate order counts and revenue for each category.

## Tech stack

- Python
- CSV
- Standard library
- unittest

## Run

From this folder:

```bash
python src/pipeline.py
python -m unittest discover -s tests -v
```

## Output

The pipeline creates these files in the `output/` folder:

- `bronze_orders.csv`
- `silver_orders.csv`
- `gold_sales_by_category.csv`
- `data_quality_report.csv`

## Validation

The sample dataset contains 10 records. The current run produces 7 valid records, rejects 2 records, and removes 1 duplicate.

The test suite contains 4 unit tests covering duplicate removal, cancelled orders, invalid amounts, and valid records.

See [execution report](docs/execution-report.md) for the run results.
