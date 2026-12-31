# IPL Player Performance Dashboard (Project #21)

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://ipl-player-performance-dashboard.streamlit.app/)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/)

A simple, end-to-end **Python + Oracle SQL + Streamlit** analytics project covering IPL match and ball-by-ball data from **2008 to 2026** (1,243 matches, 295,557 regular-innings deliveries, 806 players).

## Project Structure
```text
IPL-Simple-Project-21/
├── app.py                          # Interactive Streamlit Dashboard (4 pages)
├── run_project.py                  # Single command to run ETL, SQL checks, charts & tests
├── data/
│   ├── raw/                        # Raw IPL matches.csv, deliveries.csv, player_metadata.csv
│   └── powerbi/                    # Cleaned star-schema CSVs (also used by Streamlit & Oracle)
├── src/
│   ├── config.py
│   ├── constants.py
│   ├── exporter.py
│   ├── metrics.py
│   ├── validators.py
│   ├── etl_pipeline.py             # Python cleaning, aggregation, edge-case handling & verification
│   ├── sql_verification.py         # Local SQL verification (RANK, DENSE_RANK, NULLIF, 5-player check)
│   └── generate_charts.py          # Generates 4 PNG charts in reports/charts/
├── notebooks/
│   └── 01_ipl_player_analysis.ipynb # Interactive EDA, edge-case audit & plots
├── sql/
│   ├── 01_ddl.sql                  # Oracle DDL (star schema tables & foreign keys)
│   ├── 02_load_guide.md            # Oracle SQL Developer / SQL*Loader import guide
│   ├── 03_analytics_queries.sql    # GROUP BY, RANK, DENSE_RANK, NULLIF & 5-player verification
│   └── 04_views.sql                # Oracle reporting views
├── powerbi/
│   └── POWERBI_BUILD_GUIDE.md      # Optional guide + DAX measures for Power BI Desktop
├── docs/
│   ├── problem_statement_and_kpis.md
│   └── star_schema.md
├── reports/
│   ├── charts/                     # Generated PNG summary charts
│   ├── five_player_verification.csv
│   ├── data_quality_report.md
│   └── insights_summary.md
├── tests/
│   └── test_pipeline.py            # Automated tests for not-outs, rank ties, zero balls & 5 players
└── requirements.txt
```

## Quickstart
1. **Launch the Interactive Streamlit Dashboard**:
   ```powershell
   streamlit run app.py
   ```
2. **Run the Full Data Pipeline, SQL Checks, Charts & Tests**:
   ```powershell
   python run_project.py
   ```
3. **Run Oracle SQL Scripts** (optional database layer):
   Execute [sql/01_ddl.sql](sql/01_ddl.sql), load the CSVs using [sql/02_load_guide.md](sql/02_load_guide.md), then run [sql/04_views.sql](sql/04_views.sql) and [sql/03_analytics_queries.sql](sql/03_analytics_queries.sql).

## Live Links
- **Interactive Streamlit Dashboard:** https://ipl-player-performance-dashboard.streamlit.app/
- **GitHub Repository:** https://github.com/YakshBH/ipl-player-performance-dashboard

## Tech Stack
| Layer | Tools |
|---|---|
| Data Cleaning & ETL | Python, pandas, NumPy |
| Relational Warehouse & SQL | Oracle SQL (DDL, Views, Window Functions), SQLite verification |
| Interactive Visualization | Streamlit, Plotly, Matplotlib |
| Quality Assurance | pytest, automated 5-player benchmark reconciliation |

## Key Test Cases Covered
| Case | Handling |
|---|---|
| Not-out innings | `batting_average = runs / dismissals`; `NULL` when `dismissals = 0` |
| Ties in rank | Both `RANK()` (`min`) and `DENSE_RANK()` (`dense`) computed |
| Missing / zero balls | `safe_divide()` and SQL `NULLIF(..., 0)` avoid divide-by-zero |

## 5-Player Official Reconciliation
| Player | Runs | Batting Avg | Strike Rate | Wickets | Economy |
|---|---:|---:|---:|---:|---:|
| V Kohli | 9,336 | 40.42 | 134.80 | 4 | 8.80 |
| RG Sharma | 7,329 | 29.91 | 132.92 | 15 | 8.02 |
| MS Dhoni | 5,439 | 38.30 | 137.45 | 0 | N/A |
| YS Chahal | 37 | 5.29 | 43.02 | 233 | 8.05 |
| JJ Bumrah | 75 | 9.38 | 87.21 | 187 | 7.34 |

## Documentation & Reports
- [Data Dictionary](docs/data_dictionary.md)
- [Problem Statement & KPIs](docs/problem_statement_and_kpis.md)
- [Star Schema Diagram](docs/star_schema.md)
- [Data Quality Report](reports/data_quality_report.md)
- [Insights Summary](reports/insights_summary.md)

- [Deployment Guide](docs/deployment_guide.md)
- [Testing Guide](docs/testing_guide.md)
