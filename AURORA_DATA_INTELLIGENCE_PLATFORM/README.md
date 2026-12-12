# AURORA DATA INTELLIGENCE PLATFORM
### Enterprise-style Data Engineering • Analytics • Data Quality • BI

**Prepared by: Data ANALYST Emirhan KARAASLAN**

A reusable Python analytics platform designed to take tabular data from raw files to trustworthy, explainable business insights. It includes an ETL pipeline, data-quality profiling, KPI generation, anomaly detection, SQLite persistence, interactive Streamlit dashboard, exports, synthetic-data generation, and automated tests.

> Demo data is synthetic. Do not use real personal, medical, financial-account, or confidential data without appropriate authorization and safeguards.

## Capabilities
- CSV / Excel ingestion
- Schema checks and configurable column mapping
- Data cleaning, duplicate handling, missing-value reporting
- KPI and time-series summaries
- IQR-based anomaly flags (review indicators, not proof of fraud)
- SQLite storage for repeatable runs
- Streamlit dashboard with Plotly charts
- CSV and Excel report export
- Reproducible synthetic dataset generation
- Logging, configuration, modular architecture, and unit tests

## Project structure
```text
AURORA_DATA_INTELLIGENCE_PLATFORM/
├── app.py
├── run_pipeline.py
├── generate_demo_data.py
├── requirements.txt
├── .gitignore
├── README.md
├── LICENSE
├── config/
│   └── settings.yaml
├── data/
│   ├── raw/.gitkeep
│   └── processed/.gitkeep
├── reports/.gitkeep
├── database/.gitkeep
├── docs/
│   └── ARCHITECTURE.md
├── src/aurora/
│   ├── __init__.py
│   ├── config.py
│   ├── ingestion.py
│   ├── quality.py
│   ├── analytics.py
│   ├── anomaly.py
│   ├── storage.py
│   ├── pipeline.py
│   └── reporting.py
└── tests/
    ├── test_quality.py
    └── test_analytics.py
```

## Requirements
- Python 3.11 or newer (tested design target includes Python 3.14)
- Windows, macOS, or Linux
- Recommended: 8 GB RAM for medium-sized files; large datasets may need more memory

## Installation (Windows PowerShell)
Open PowerShell in the extracted project folder:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If `py -3.14` is unavailable, use your installed interpreter directly:
```powershell
& "$env:LOCALAPPDATA\Python\pythoncore-3.14-64\python.exe" -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Quick start
1. Generate a sample dataset:
```powershell
python generate_demo_data.py --rows 50000
```
2. Run the ETL and analytics pipeline:
```powershell
python run_pipeline.py --input data/raw/demo_orders.csv
```
3. Launch the dashboard:
```powershell
streamlit run app.py
```
4. Open the local address printed by Streamlit in your browser.

## Use your own data
Put a CSV or Excel file in `data/raw/`, then run:
```powershell
python run_pipeline.py --input data/raw/your_file.csv
```
The default example expects columns `order_id`, `order_date`, `region`, `category`, `quantity`, `unit_price`, and `status`. Edit `config/settings.yaml` to adapt names and thresholds. Keep private data out of GitHub.

## Tests
```powershell
python -m pytest -q
```

## Output files
- `data/processed/cleaned_data.csv`
- `reports/data_quality.json`
- `reports/kpi_summary.json`
- `reports/anomaly_flags.csv`
- `reports/aurora_report.xlsx`
- `database/aurora.db`

## GitHub publishing
```powershell
git init
git add .
git commit -m "Initial release: Aurora Data Intelligence Platform"
git branch -M main
git remote add origin https://github.com/USERNAME/AURORA_DATA_INTELLIGENCE_PLATFORM.git
git push -u origin main
```
Before publishing, inspect the data folder and remove any private or confidential files.

## Roadmap
- Parquet and DuckDB support
- Incremental ingestion and scheduled jobs
- Role-based access and audit trails
- Great Expectations integration
- Forecasting module with backtesting
- Docker deployment and CI workflow

## License
MIT. See `LICENSE`.
