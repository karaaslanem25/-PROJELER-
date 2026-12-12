import pandas as pd
from src.aurora.analytics import build_kpis

def test_kpi_values():
    df = pd.DataFrame({
        "revenue": [100.0, 200.0], "quantity": [1, 2],
        "region": ["Marmara", "Aegean"], "status": ["completed", "pending"]
    })
    result = build_kpis(df)
    assert result["records"] == 2
    assert result["total_revenue"] == 300.0
    assert result["completion_rate_pct"] == 50.0
