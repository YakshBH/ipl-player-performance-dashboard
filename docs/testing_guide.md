# Testing & Verification Guide

## Running the Full Test Suite
```powershell
python -m pytest -v
```

## Test Modules
- `tests/test_pipeline.py`: Not-out averages, rank ties, zero/missing balls, Super Overs, retired hurt, non-striker run-outs, and 5-player verification.
- `tests/test_metrics.py`: Unit tests for every KPI formula in `src/metrics.py`.
- `tests/test_validators.py`: Automated star-schema data quality checks.
- `tests/test_sql_verification.py`: SQL vs. Python aggregation parity tests.
- `tests/test_exporter.py`, `tests/test_constants.py`, `tests/test_app_helpers.py`: Exporter, constant, and Streamlit helper coverage.
