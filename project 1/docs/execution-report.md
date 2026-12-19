# Execution Report

This report records a local verification run of the included synthetic retail-orders dataset.

## Commands

```bash
python src/pipeline.py
python src/workflow.py
python -m unittest discover -s tests -v
```

## Verified dataset counts

- Input records: 12
- Valid completed orders: 8
- Rejected records: 3
- Duplicate valid order IDs removed: 1
- Gold date/category summary rows: 7

The rejected rows are one missing customer ID, one non-positive quantity, and one cancelled order. The repeated R1007 order is counted as a duplicate and removed from the Silver data.

## Verification results

Local verification completed successfully on 2026-12-19.

- `python src/pipeline.py`: completed; 12 input, 8 valid, 3 rejected, 1 duplicate removed, 7 Gold rows.
- `python src/workflow.py`: all three tasks (`extract_orders`, `transform_orders`, `load_orders`) reported `SUCCESS` with the same counts.
- `python -m unittest discover -s tests -v`: 10 tests passed; 0 failures and 0 errors.

The generated CSV outputs are included in `data/output/`.


## PySpark extension runtime check

The PySpark implementation and optional integration test have been added under `pyspark/`. A runtime check was attempted on 2026-12-20. Java 21 was present, but PySpark was not installed. Installing PySpark could not complete because the package index was unreachable from the execution environment. Therefore the Spark integration test and Parquet output generation remain **not runtime-verified**. This is an environment limitation, not a passing test result. Run the instructions in `pyspark/README.md` in a Java-compatible environment to complete verification.
