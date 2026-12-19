"""Optional local Spark integration test.

Run from this folder:
    python -m unittest discover -s tests -v
"""
import tempfile
import unittest
from pathlib import Path

try:
    from pyspark.sql import SparkSession
    from pyspark_pipeline_placeholder import unused  # replaced below
except ImportError:
    SparkSession = None


class SparkPipelineIntegrationTests(unittest.TestCase):
    @unittest.skipIf(SparkSession is None, "PySpark is not installed")
    def test_sample_dataset_counts(self):
        import sys
        source = Path(__file__).resolve().parents[1] / "src"
        sys.path.insert(0, str(source))
        from spark_pipeline import run_pipeline

        project_root = Path(__file__).resolve().parents[2]
        input_path = project_root / "data" / "input" / "orders.csv"
        with tempfile.TemporaryDirectory() as temp:
            spark = (
                SparkSession.builder
                .master("local[2]")
                .appName("Project1-Spark-Test")
                .config("spark.ui.enabled", "false")
                .getOrCreate()
            )
            spark.sparkContext.setLogLevel("ERROR")
            try:
                result = run_pipeline(spark, str(input_path), str(Path(temp) / "output"))
                self.assertEqual(result["input_records"], 12)
                self.assertEqual(result["valid_records"], 8)
                self.assertEqual(result["rejected_records"], 3)
                self.assertEqual(result["duplicate_records_removed"], 1)
                self.assertEqual(result["gold_records"], 7)
            finally:
                spark.stop()


if __name__ == "__main__":
    unittest.main()
