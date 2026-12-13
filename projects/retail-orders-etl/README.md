# Retail Orders ETL Pipeline

A beginner-friendly batch ETL project using Python and CSV files. It demonstrates a Bronze → Silver → Gold workflow without requiring cloud services.

## Pipeline
1. Bronze: preserve the raw input rows.
2. Silver: validate required fields, remove duplicate order IDs, and keep valid completed orders with positive amounts.
3. Gold: aggregate revenue and order counts by category.

## Run
From this directory:

```bash
python src/pipeline.py
python -m unittest discover -s tests -v
```

Outputs are written to `output/`. The sample dataset is synthetic and contains no personal information.