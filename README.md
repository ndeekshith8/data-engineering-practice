# Data Engineering Practice

A practical learning repository documenting my progress in Data Engineering through exercises and projects.

## Skills in progress

- Python
- SQL
- Data cleaning with Pandas
- PySpark
- ETL pipelines
- Data quality and testing
- AWS data services

## Repository structure

- `docs/` — learning roadmap
- `practice/` — daily exercises
- `projects/` — hands-on Data Engineering projects

## Project: Retail Orders ETL

A Python batch pipeline that processes retail order data through Bronze, Silver, and Gold stages. It includes data validation, duplicate handling, category-level aggregation, and unit tests.

### Run

```bash
cd projects/retail-orders-etl
python src/pipeline.py
python -m unittest discover -s tests -v
```

Project details and results are available in the project folder.
