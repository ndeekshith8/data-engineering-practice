# Day 15 — Local ETL Practice

A small Python ETL exercise for reading order records, removing duplicate order IDs, validating required values, and writing a clean CSV.

## Run

From this folder:

```bash
python src/etl.py
python -m unittest discover -s tests -v
```

## Expected result

- Raw records: 6
- Clean records: 5
- Duplicate order ID removed: 1
- Output: `output/clean_orders.csv`

This is a local Python exercise that demonstrates an ETL workflow. It does not claim that a Databricks Job or Workflow was deployed or executed.
