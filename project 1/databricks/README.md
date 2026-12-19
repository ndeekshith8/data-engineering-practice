# Running Project 1 on Databricks

The PySpark script in `../pyspark/src/spark_pipeline.py` can be run as a Databricks Python task.

## 1. Prepare the files

1. Create a Databricks workspace and a compute resource that supports your chosen Databricks Runtime.
2. Upload `data/input/orders.csv` to a workspace-accessible location, such as a Unity Catalog Volume or DBFS location supported by your workspace.
3. Upload the PySpark source file to a workspace folder or make it available through a Databricks Git folder.

## 2. Run the script

Create a Job with a Python script task pointing to `spark_pipeline.py`. Configure parameters similar to:

```text
--input /Volumes/<catalog>/<schema>/<volume>/project1/orders.csv
--output /Volumes/<catalog>/<schema>/<volume>/project1/output
```

Use paths that exist in your own workspace. The placeholders above are not real catalog resources.

## 3. Check the output

The script writes these Parquet datasets beneath the output path:

- `bronze_orders`
- `silver_orders`
- `rejected_orders`
- `gold_daily_category_sales`
- `data_quality_report`

## 4. Workflow configuration

For a single-task Job, run the script as one Python task. To practice a multi-task DAG, split extraction, transformation, and loading into separate scripts and configure task dependencies in the Databricks Workflows UI. The local `workflow.py` demonstrates the dependency concept but is not itself a Databricks Job definition.

## Important

No Databricks workspace, cluster, Job, schedule, or cloud output is provisioned by this repository. Configure and run those resources in your own account. Review workspace pricing and compute termination settings before starting compute.
