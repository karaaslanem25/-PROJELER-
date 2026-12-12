import pandas as pd

def flag_revenue_outliers(df, multiplier=1.5):
    """Flag statistical outliers using IQR; flags require human review."""
    result = df.copy()
    if result.empty:
        result["revenue_outlier"] = False
        return result
    q1 = result["revenue"].quantile(0.25)
    q3 = result["revenue"].quantile(0.75)
    iqr = q3 - q1
    lower, upper = q1 - multiplier * iqr, q3 + multiplier * iqr
    result["revenue_outlier"] = (result["revenue"] < lower) | (result["revenue"] > upper)
    return result
