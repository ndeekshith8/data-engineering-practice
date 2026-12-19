# PySpark Extension

This folder adds a distributed-processing implementation of Project 1. It reads the same sample CSV used by the standard Python pipeline and creates Parquet datasets for Bronze, Silver, Gold, rejected records, and the data-quality report.

## Requirements

- Python 3.10+
- Java runtime supported by your Spark release
- PySpark 3.4+ (Spark SQL `try_cast` is used for safe numeric parsing)

Install PySpark locally:

```bash
python -m pip install pyspark
```

## Run locally

From the `project 1/pyspark` folder:

```bash
spark-submit src/spark_pipeline.py --input ../data/input/orders.csv --output ../data/spark_output
```

You can also run it with Python after installing PySpark:

```bash
python src/spark_pipeline.py --input ../data/input/orders.csv --output ../data/spark_output
```

## Expected sample counts

The included sample CSV has 12 input rows. The pipeline is designed to produce 8 valid Silver records, 3 rejected records, 1 removed duplicate, and 7 Gold summary rows.

## Output datasets

Spark writes each output as a Parquet directory (not a single CSV file):

- `bronze_orders/`
- `silver_orders/`
- `rejected_orders/`
- `gold_daily_category_sales/`
- `data_quality_report/`

To inspect an output in PySpark:

```python
silver = spark.read.parquet("../data/spark_output/silver_orders")
silver.show(truncate=False)
```

## Validation notes

The implementation reads all source columns as strings first, then performs explicit validation and safe casts. Invalid rows are written separately with a rejection reason. Duplicate detection runs after validation, consistent with the original Python implementation.

The Spark pipeline has not been executed as part of this repository upload unless a successful Spark runtime test is recorded in the execution report. Install a compatible Java and PySpark environment and run the command above to perform the runtime check.
