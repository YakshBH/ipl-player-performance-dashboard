"""Centralized filesystem paths for raw data, Power BI CSVs, and reports."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
POWERBI_DIR = BASE_DIR / "data" / "powerbi"
REPORTS_DIR = BASE_DIR / "reports"
CHARTS_DIR = REPORTS_DIR / "charts"
