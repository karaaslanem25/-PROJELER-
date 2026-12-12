from pathlib import Path
import pandas as pd

SUPPORTED = {".csv", ".xlsx", ".xls"}

def load_table(path):
    """Read a CSV or Excel file into a DataFrame."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Input file not found: {path}")
    if path.suffix.lower() not in SUPPORTED:
        raise ValueError(f"Unsupported file type: {path.suffix}")
    if path.suffix.lower() == ".csv":
        # UTF-8 with BOM is common in spreadsheet exports.
        try:
            return pd.read_csv(path, encoding="utf-8-sig")
        except UnicodeDecodeError:
            return pd.read_csv(path, encoding="cp1254")
    return pd.read_excel(path)
