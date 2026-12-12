# Architecture

```text
CSV / Excel
    |
    v
Ingestion -> Schema validation -> Cleaning & profiling
    |                              |
    v                              v
SQLite persistence            Quality report
    |
    v
KPI analytics -> Anomaly review -> CSV / Excel exports
    |
    v
Streamlit + Plotly dashboard
```

## Design principles
- Separation of concerns: ingestion, quality, analytics, storage and reporting are independent modules.
- Reproducibility: configuration and deterministic demo data generation.
- Explainability: anomaly flags use a transparent IQR rule and should be reviewed by a human.
- Extensibility: new data sources and metric modules can be added without rewriting the UI.
- Privacy: raw data is ignored by Git by default.
