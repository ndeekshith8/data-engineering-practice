# Project 1 — Retail Sales Data Pipeline

## Overview

A local batch Data Engineering project that processes retail order data from a CSV file and produces Bronze, Silver, and Gold datasets.

## What it does

1. Extracts order records from a CSV file.
2. Preserves the source records in the Bronze layer.
3. Validates required fields, dates, quantities, prices, and order status.
4. Removes duplicate order IDs and writes invalid records separately.
5. Creates a Gold summary by order date and product category.
6. Writes a data quality report and logs pipeline progress.
7. Runs a dependent workflow: extract → transform → load.

## Concepts covered

- Python and CSV processing
- ETL pipeline structure
- Bronze, Silver, and Gold layers
- Data validation and rejected records
- Duplicate handling
- Logging and error handling
- Workflow task dependencies
- Unit and integration testing
- Data aggregation

## Project structure

```text
project 1/
├── data/
│   ├── input/orders.csv
│   └── output/
│       ├── bronze_orders.csv
│       ├── silver_orders.csv
│       ├── rejected_orders.csv
│       ├── gold_daily_category_sales.csv
│       └── data_quality_report.csv
├── docs/execution-report.md
├── src/
│   ├── pipeline.py
│   └── workflow.py
├── tests/test_pipeline.py
├── pyspark/
│   ├── src/spark_pipeline.py
│   ├── tests/test_spark_pipeline.py
│   └── README.md
├── databricks/README.md
├── requirements.txt
└── README.md
```

## Requirements

- Python 3.10 or later for the base pipeline
- No third-party packages for the base pipeline
- Optional: Java and PySpark 3.5+ for the Spark extension

## Run the pipeline

From this folder:

```bash
python src/pipeline.py
```

## Run the workflow

```bash
python src/workflow.py
```

## Run tests

```bash
python -m unittest discover -s tests -v
```

## PySpark and Databricks extension

The `pyspark/` folder contains a Spark implementation that writes Parquet Bronze, Silver, Gold, rejected-record, and quality-report datasets. See `pyspark/README.md` for local commands. The `databricks/README.md` explains how to configure it as a Databricks Python task. The Spark runtime and Databricks Job still need to be run in an environment with those services installed.

## Output files

The pipeline creates these files in `data/output/`:

- `bronze_orders.csv` — source records
- `silver_orders.csv` — validated, de-duplicated completed orders
- `rejected_orders.csv` — invalid records with rejection reasons
- `gold_daily_category_sales.csv` — daily sales summary by category
- `data_quality_report.csv` — pipeline quality counts

The sample input data is synthetic and included for reproducible practice. The workflow runner is a local Python implementation; it is not a deployed Databricks Job or cloud scheduler.
