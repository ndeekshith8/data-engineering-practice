# Learning Notes: Days 16–20

These notes distinguish the exercise details recovered from earlier learning conversations from the reproducible local implementation in this folder.

## Day 16 — Workflow dependencies
- Workflow name discussed: `Day16_Retail_Orders_Workflow`.
- Task sequence: `extract_orders` → `transform_orders` → `load_orders`.
- This repository includes a local dependency-order simulation in `src/workflow.py`.
- A local simulation is not evidence of a deployed Databricks Workflow.

## Day 17 — Scheduling
- Workflow discussed: `Retail_Orders_Workflow`.
- Intended frequency: daily at 6:00 AM.
- Time zone: `Asia/Kolkata`.
- The schedule was a learning/design target. The earlier conversation recorded that the practical schedule was deferred; this repository does not claim a live schedule exists.

## Day 18 — Monitoring and error handling
Earlier exercise filenames recovered:
- `day18_error_handling.py`
- `day18_logging.py`
- `day18_data_validation.py`
- `day18_duplicate_detection.py`

Recorded exercise details:
- Quantity validation cases included `5`, `0`, `-3`, and `abc`.
- One validation run reported 5 records: 4 valid and 1 invalid; order 104 had a negative quantity.
- A duplicate-detection run reported 6 records, 5 unique IDs, and 1 duplicate (order 101).

The local reusable helpers are in `src/day18_monitoring.py`.

## Day 19 — Data quality
Earlier filename recovered: `day19_quality_check.py`.

Recorded exercise result:
- 5 total records
- 3 valid records
- 2 invalid records
- Order 103: missing customer information
- Order 104: invalid quantity

The local quality-check implementation is in `src/day19_quality.py`, with a matching test case in `tests/test_pipeline.py`.

## Day 20 — Integrated practice
The available conversation history did not contain a complete original Day 20 source file or exact project specification. The local ETL in this folder is therefore a reproducible practice implementation that brings together extraction, validation, duplicate handling, logging, rejected-record capture, and aggregation. It is not labelled as the user's original Day 20 code.
