# Data Engineering Practice: Days 16–20

A local Python practice package covering workflow dependencies, scheduling design, pipeline logging, validation, duplicate detection, data quality, and a small end-to-end ETL pipeline.

## Day-wise coverage
- Day 16: dependency-ordered workflow simulation (extract → validate → aggregate).
- Day 17: scheduling plan for a daily 6:00 AM run in Asia/Kolkata. No live scheduler was configured.
- Day 18: logging, quantity validation, error handling, and duplicate detection helpers.
- Day 19: required-field and quantity quality checks.
- Day 20: integrated CSV ETL with Bronze, Silver, rejected-record, Gold, and quality-report outputs.

## Run
```bash
python src/pipeline.py
python -m unittest discover -s tests -v
```
The code uses only the Python standard library.

## Input and output
Input: `data/input/orders.csv`

Generated files in `data/output/`:
- `bronze_orders.csv`
- `silver_orders.csv`
- `rejected_orders.csv`
- `gold_sales_by_product.csv`
- `data_quality_report.json`

## Scope
These files provide a reproducible local implementation of the topics and exercise details recovered from the learning conversations. Day 16 is a local workflow simulation, not a deployed Databricks Job. Day 17 records the intended schedule only. The Day 20 pipeline is a local practice project.
