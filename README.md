# Data Engineering Practice

A practical repository for learning Data Engineering through exercises and tested projects.

## Learning areas

- Databricks and Lakehouse fundamentals
- Apache Spark and PySpark
- DataFrames and file operations
- Delta Lake and Databricks SQL
- Unity Catalog and data ingestion
- Bronze-to-Silver transformations
- Python ETL, validation, and testing

## Repository contents

- `docs/` — learning roadmap and progress notes
- `practice/` — daily exercises
- `projects/` — complete hands-on projects
- `project 1/` — retail sales ETL mini-project integrating concepts through Day 20, with a PySpark extension (Spark 3.5+) and Databricks run guide

## Projects

### Project 1 — Retail Sales Data Pipeline

A local Python batch pipeline that processes a synthetic retail-orders dataset through Bronze, Silver, and Gold layers. It includes validation, duplicate handling, rejected-record output, daily/category aggregation, a quality report, a dependent workflow runner, and tests.

Base Python pipeline verified locally: 12 input records, 8 valid, 3 rejected, 1 duplicate removed, 7 Gold summary rows, and 10 passing tests. A PySpark implementation and Databricks execution guide are included; the Spark runtime has not yet been executed.

Run it:

```bash
cd "project 1"
python src/pipeline.py
python src/workflow.py
python -m unittest discover -s tests -v
```

### Retail Orders ETL

A local Python batch pipeline that reads retail orders and creates Bronze, Silver, and Gold outputs. It includes validation, duplicate handling, rejected-record output, category aggregation, and unit tests.

### Day 15 Local ETL

A small exercise that reads six order records, removes a duplicate order ID, and writes five clean records. It demonstrates a local ETL workflow; it is not a deployed Databricks Job.

## Run the Retail Orders ETL

```bash
cd projects/retail-orders-etl
python src/pipeline.py
python -m unittest discover -s tests -v
```

## Run the Day 15 exercise

```bash
cd practice/day-15-local-etl
python src/etl.py
python -m unittest discover -s tests -v
```

### Days 16–20 practice

A verified local practice package covering workflow dependencies, scheduling design, monitoring, data quality, and an integrated ETL pipeline is available in `practice/days-16-20/`. See its README for execution instructions and scope notes.

```bash
cd practice/days-16-20
python src/pipeline.py
python -m unittest discover -s tests -v
```

All current Python projects use the standard library and do not require third-party packages.
