import pandas as pd

def build_kpis(df):
    """Calculate high-level operational and commercial KPIs."""
    if df.empty:
        return {
            "records": 0, "total_revenue": 0.0, "average_order_value": 0.0,
            "units_sold": 0, "unique_regions": 0, "completion_rate_pct": 0.0
        }
    revenue = float(df["revenue"].sum())
    completed = df["status"].eq("completed").mean() * 100
    return {
        "records": int(len(df)),
        "total_revenue": round(revenue, 2),
        "average_order_value": round(float(df["revenue"].mean()), 2),
        "units_sold": int(df["quantity"].sum()),
        "unique_regions": int(df["region"].nunique()),
        "completion_rate_pct": round(float(completed), 2),
    }

def revenue_by_period(df, frequency="ME"):
    """Aggregate revenue over time; ME means month-end."""
    if df.empty:
        return pd.DataFrame(columns=["period", "revenue"])
    result = (df.set_index("order_date").resample(frequency)["revenue"]
              .sum().reset_index())
    return result.rename(columns={"order_date": "period"})

def group_summary(df, column):
    """Return revenue and record counts grouped by a chosen dimension."""
    if df.empty or column not in df:
        return pd.DataFrame(columns=[column, "revenue", "records"])
    return (df.groupby(column, dropna=False)
            .agg(revenue=("revenue", "sum"), records=("order_id", "count"))
            .reset_index().sort_values("revenue", ascending=False))
