# Architecture

```text
World Bank API (Türkiye / TUR) ─┐
                               ├─> Pandas validation -> Plotly dashboard -> CSV
Official CSV/XLSX downloads ────┘                         |
                                                          └-> SQLite
```

Connectors are intentionally separate from the dashboard. New official source adapters can be added in `src/aurora_turkey/`. Every dataset should retain institution, URL, unit, geography and reference period metadata.
