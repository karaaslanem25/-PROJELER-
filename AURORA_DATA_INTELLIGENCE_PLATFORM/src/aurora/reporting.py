import json
from pathlib import Path
import pandas as pd

def write_json(data, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

def export_excel(df, kpis, quality, path):
    """Create a workbook with data, KPI and quality sheets."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="Cleaned Data", index=False)
        pd.DataFrame([kpis]).to_excel(writer, sheet_name="KPIs", index=False)
        pd.DataFrame([
            {"metric": "rows", "value": quality["row_count"]},
            {"metric": "columns", "value": quality["column_count"]},
            {"metric": "duplicate_rows", "value": quality["duplicate_rows"]},
        ]).to_excel(writer, sheet_name="Data Quality", index=False)
