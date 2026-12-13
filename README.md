# Data Engineering Practice

A hands-on 31-day Data Engineering learning journey, with practical exercises, documented progress, and portfolio projects.

## Repository structure
- `docs/` — 31-day learning roadmap
- `practice/` — daily exercises and solutions
- `projects/retail-orders-etl/` — Python batch ETL project using Bronze, Silver, and Gold layers

## Featured project: Retail Orders ETL
The project reads a sample retail orders CSV, preserves raw data in Bronze, validates and deduplicates records into Silver, and creates category-level sales summaries in Gold. It includes automated unit tests.

### Run the project
```bash
cd projects/retail-orders-etl
python src/pipeline.py
python -m unittest discover -s tests -v
```

## Learning roadmap
See [`docs/31-day-roadmap.md`](docs/31-day-roadmap.md).

## Evidence and integrity
This repository is intended to document real practice. Add screenshots, platform links, scores, and certificates only after completing the corresponding work. Course completion certificates and professional certifications should be labelled accurately.

## Tools
Python, SQL, Pandas, PySpark, Git, and AWS fundamentals.
