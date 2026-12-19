"""PySpark version of the Project 1 retail orders ETL pipeline.

Run locally:
    spark-submit src/spark_pipeline.py --input ../data/input/orders.csv --output ../data/spark_output

Run as a Databricks Python task with DBFS paths:
    python spark_pipeline.py --input dbfs:/FileStore/project1/orders.csv --output dbfs:/FileStore/project1/output
"""

import argparse
import logging
from pyspark.sql import SparkSession, functions as F
from pyspark.sql.types import StructType, StructField, LongType

REQUIRED_COLUMNS = [
    "order_id", "order_date", "customer_id", "product",
    "category", "quantity", "unit_price", "status",
]

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger("project1-pyspark")


def read_source(spark, input_path):
    """Read source CSV as strings so validation controls type conversion."""
    frame = (
        spark.read
        .option("header", True)
        .option("mode", "FAILFAST")
        .csv(input_path)
    )
    missing = [name for name in REQUIRED_COLUMNS if name not in frame.columns]
    if missing:
        raise ValueError("Input CSV is missing required columns: " + ", ".join(missing))
    return frame.select(*REQUIRED_COLUMNS)


def transform_orders(raw):
    """Return normalized rows with a validation reason column."""
    normalized = raw
    for name in REQUIRED_COLUMNS:
        normalized = normalized.withColumn(name, F.trim(F.col(name)))

    normalized = (
        normalized
        .withColumn("_parsed_timestamp", F.expr("try_to_timestamp(order_date, 'yyyy-MM-dd')"))
        .withColumn("_parsed_date", F.to_date(F.col("_parsed_timestamp")))
        .withColumn("_quantity", F.expr("try_cast(quantity AS INT)"))
        .withColumn("_unit_price", F.expr("try_cast(unit_price AS DECIMAL(18,2))"))
    )

    missing_condition = None
    for name in REQUIRED_COLUMNS:
        condition = F.col(name).isNull() | (F.col(name) == "")
        missing_condition = condition if missing_condition is None else (missing_condition | condition)

    reasons = F.concat_ws(
        "|",
        F.when(missing_condition, F.lit("missing_required_fields")),
        F.when(F.col("_parsed_date").isNull(), F.lit("invalid_order_date")),
        F.when(F.col("_quantity").isNull(), F.lit("invalid_quantity")),
        F.when(F.col("_quantity") <= 0, F.lit("quantity_must_be_positive")),
        F.when(F.col("_unit_price").isNull(), F.lit("invalid_unit_price")),
        F.when(F.col("_unit_price") <= F.lit(0), F.lit("unit_price_must_be_positive")),
        F.when(F.lower(F.col("status")) != "completed", F.lit("order_not_completed")),
    )

    checked = normalized.withColumn("reject_reason", reasons)
    rejected = checked.filter(F.col("reject_reason") != "").select(
        *REQUIRED_COLUMNS, "reject_reason"
    )

    valid = checked.filter(F.col("reject_reason") == "")
    valid = (
        valid
        .withColumn("order_date", F.date_format(F.col("_parsed_date"), "yyyy-MM-dd"))
        .withColumn("quantity", F.col("_quantity"))
        .withColumn("unit_price", F.col("_unit_price"))
        .withColumn(
            "line_total",
            (F.col("_quantity").cast("DECIMAL(18,2)") * F.col("_unit_price")).cast("DECIMAL(18,2)")
        )
        .select(*REQUIRED_COLUMNS, "line_total")
    )

    # Duplicate handling is applied only after validation, matching the Python pipeline.
    valid_count = valid.count()
    unique = valid.dropDuplicates(["order_id"])
    duplicate_count = valid_count - unique.count()
    return unique, rejected, duplicate_count


def create_gold(silver):
    """Aggregate sales by order date and product category."""
    return (
        silver.groupBy("order_date", "category")
        .agg(
            F.count("*").alias("order_count"),
            F.sum("quantity").alias("units_sold"),
            F.sum("line_total").cast("DECIMAL(20,2)").alias("revenue"),
        )
        .orderBy("order_date", "category")
    )


def run_pipeline(spark, input_path, output_path):
    """Run Bronze, Silver, and Gold processing and write Parquet datasets."""
    logger.info("Reading source data from %s", input_path)
    raw = read_source(spark, input_path)
    input_count = raw.count()

    bronze_path = f"{output_path.rstrip('/')}/bronze_orders"
    silver_path = f"{output_path.rstrip('/')}/silver_orders"
    rejected_path = f"{output_path.rstrip('/')}/rejected_orders"
    gold_path = f"{output_path.rstrip('/')}/gold_daily_category_sales"
    quality_path = f"{output_path.rstrip('/')}/data_quality_report"

    raw.write.mode("overwrite").parquet(bronze_path)

    silver, rejected, duplicate_count = transform_orders(raw)
    rejected_count = rejected.count()
    valid_count = silver.count()
    gold = create_gold(silver)
    gold_count = gold.count()

    silver.write.mode("overwrite").parquet(silver_path)
    rejected.write.mode("overwrite").parquet(rejected_path)
    gold.write.mode("overwrite").parquet(gold_path)

    quality_schema = StructType([
        StructField("input_records", LongType(), False),
        StructField("valid_records", LongType(), False),
        StructField("rejected_records", LongType(), False),
        StructField("duplicate_records_removed", LongType(), False),
        StructField("gold_records", LongType(), False),
    ])
    quality = spark.createDataFrame(
        [(input_count, valid_count, rejected_count, duplicate_count, gold_count)],
        schema=quality_schema,
    )
    quality.write.mode("overwrite").parquet(quality_path)

    summary = {
        "input_records": input_count,
        "valid_records": valid_count,
        "rejected_records": rejected_count,
        "duplicate_records_removed": duplicate_count,
        "gold_records": gold_count,
        "output_path": output_path,
    }
    logger.info("PySpark pipeline completed: %s", summary)
    return summary


def main():
    parser = argparse.ArgumentParser(description="Project 1 retail orders PySpark ETL")
    parser.add_argument("--input", required=True, help="Source CSV path")
    parser.add_argument("--output", required=True, help="Output directory")
    args = parser.parse_args()

    spark = SparkSession.builder.appName("Project1-Retail-Orders-ETL").getOrCreate()
    try:
        result = run_pipeline(spark, args.input, args.output)
        print(result)
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
