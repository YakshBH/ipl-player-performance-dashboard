# Deployment Guide

## 1. Local Execution
```powershell
pip install -r requirements.txt
python run_project.py
streamlit run app.py
```

## 2. Streamlit Community Cloud
- Repository: `YakshBH/ipl-player-performance-dashboard`
- Branch: `main`
- Main file path: `app.py`
- Live URL: https://ipl-player-performance-dashboard.streamlit.app/

## 3. Continuous Integration
Every push or pull request targeting `main` runs `.github/workflows/ci.yml` to verify all pytest cases and SQL parity checks.
