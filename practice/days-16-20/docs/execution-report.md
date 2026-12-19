# Days 16–20 Execution Report

## Verification environment
- Python standard library only
- Input: `data/input/orders.csv`
- Command: `python src/pipeline.py`
- Test command: `python -m unittest discover -s tests -v`

## Pipeline result
- Input records: 7
- Valid records: 3
- Invalid records: 3
- Duplicate records removed: 1
- Pipeline exit status: 0

## Rejection details
- Order 103: missing customer ID
- Order 104: quantity must be positive
- Order 106: order status is cancelled

## Gold output
| Product | Orders | Units sold | Revenue |
|---|---:|---:|---:|
| Keyboard | 1 | 2 | 1500.00 |
| Mouse | 1 | 3 | 1200.00 |
| USB Cable | 1 | 5 | 750.00 |

## Code checks
- Python compilation: passed for all source and test files
- `src/pipeline.py`: executed successfully
- `src/workflow.py`: executed successfully
- `src/day18_monitoring.py`: executed successfully
- `src/day19_quality.py`: executed successfully
- Unit tests: 9 passed, 0 failed

## Scope and provenance
This package is a local, reproducible implementation of the topics and exercise details recovered from the learning conversations. The Day 16 workflow is a local dependency-order simulation, not a deployed Databricks Job. Day 17 records the intended daily 6:00 AM Asia/Kolkata schedule; no live scheduler was configured. The sample CSV is a practice dataset prepared for this repository package. Historical Day 18 and Day 19 exercise results are described in the learning notes; they are not represented as output from this new sample pipeline.
