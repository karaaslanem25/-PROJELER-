import pandas as pd

def profile(df):
    return {
        "rows": int(len(df)),
        "columns": int(len(df.columns)),
        "duplicates": int(df.duplicated().sum()),
        "missing": {str(k): int(v) for k,v in df.isna().sum().items()},
    }

def clean_import(df):
    out = df.copy()
    out.columns = [str(c).strip() for c in out.columns]
    out = out.drop_duplicates()
    return out
