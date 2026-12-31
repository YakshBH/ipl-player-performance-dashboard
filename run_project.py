"""
Single-command entrypoint for IPL Player Performance Dashboard (Project #21).

Runs:
1. Python ETL & CSV generation (data/powerbi/*.csv)
2. Local SQL verification against the star-schema CSVs
3. Chart generation (reports/charts/*.png)
4. Pytest verification suite
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

import pandas as pd
from src.config import POWERBI_DIR, REPORTS_DIR
from src.etl_pipeline import run_pipeline
from src.exporter import export_data_quality_summary
from src.validators import run_all_validations
from src.generate_charts import generate_all_charts
from src.sql_verification import run_sql_checks


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run IPL Project #21 pipeline")
    parser.add_argument("--skip-charts", action="store_true", help="Skip PNG chart generation")
    parser.add_argument("--skip-tests", action="store_true", help="Skip pytest run")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    print("1/4 Running Python ETL & CSV export...")
    summary = run_pipeline()
    for k, v in summary.items():
        print(f"    {k}: {v}")

    val_status = run_all_validations(
        pd.read_csv(POWERBI_DIR / "dim_match.csv"),
        pd.read_csv(POWERBI_DIR / "dim_season.csv"),
        pd.read_csv(POWERBI_DIR / "fact_batting_career.csv"),
        pd.read_csv(POWERBI_DIR / "fact_bowling_career.csv"),
    )
    assert all(val_status.values()), f"Validation failed: {val_status}"
    print("    validations:", val_status)
    bat_c = pd.read_csv(POWERBI_DIR / "fact_batting_career.csv")
    bowl_c = pd.read_csv(POWERBI_DIR / "fact_bowling_career.csv")
    export_data_quality_summary(summary, val_status, bat_c, bowl_c, REPORTS_DIR / "data_quality_summary.json")

    print("\n2/4 Running SQL verification queries (RANK, DENSE_RANK, NULLIF, 5-player check)...")
    sql_results = run_sql_checks()
    print(sql_results["five_players"].to_string(index=False))

    if not args.skip_charts:
        print("\n3/4 Generating visual charts in reports/charts/...")
        charts = generate_all_charts()
        for chart in charts:
            print(f"    Created {chart.name}")

    if not args.skip_tests:
        print("\n4/4 Running pytest edge-case & benchmark suite...")
        res = subprocess.run(
            [sys.executable, "-m", "pytest", "-v"],
            cwd=Path(__file__).resolve().parent,
            check=False,
        )
        return res.returncode
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
