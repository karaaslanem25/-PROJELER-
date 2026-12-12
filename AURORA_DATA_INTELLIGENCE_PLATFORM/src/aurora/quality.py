import pandas as pd

def validate_schema(df, required_columns):
    """Return missing required columns; raise a clear error if schema is incomplete."""
    missing = [column for column in required_columns if column not in df.columns]
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(missing))
    return True

def profile_data(df):
    """Create a compact, JSON-serializable data quality profile."""
    missing = df.isna().sum()
    return {
        "row_count": int(len(df)),
        "column_count": int(len(df.columns)),
        "duplicate_rows": int(df.duplicated().sum()),
        "missing_by_column": {str(k): int(v) for k, v in missing.items()},
        "missing_pct_by_column": {
            str(k): round(float(v / max(len(df), 1) * 100), 2)
            for k, v in missing.items()
        },
        "dtypes": {str(k): str(v) for k, v in df.dtypes.items()},
    }

def clean_data(df, config):
    """Apply conservative, documented cleaning rules."""
    result = df.copy()
    result.columns = [str(c).strip() for c in result.columns]
    result["order_date"] = pd.to_datetime(result["order_date"], errors="coerce")
    for column in ("quantity", "unit_price"):
        result[column] = pd.to_numeric(result[column], errors="coerce")
    result["region"] = result["region"].astype("string").str.strip()
    result["category"] = result["category"].astype("string").str.strip()
    result["status"] = result["status"].astype("string").str.strip().str.lower()

    policy = config.get("quality", {}).get("duplicate_policy", "keep_first")
    if policy == "keep_first":
        result = result.drop_duplicates(subset=["order_id"], keep="first")
    elif policy == "keep_last":
        result = result.drop_duplicates(subset=["order_id"], keep="last")

    result = result.dropna(subset=["order_id", "order_date"])
    result = result[result["quantity"] >= config["quality"].get("min_quantity", 0)]
    result = result[result["unit_price"] >= config["quality"].get("min_unit_price", 0)]
    result["revenue"] = result["quantity"] * result["unit_price"]
    return result.reset_index(drop=True)
