from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st
from src.aurora.analytics import build_kpis, revenue_by_period, group_summary
from src.aurora.anomaly import flag_revenue_outliers
from src.aurora.config import ROOT
from src.aurora.ingestion import load_table
from src.aurora.quality import clean_data, profile_data
from src.aurora.config import load_config

st.set_page_config(page_title="AURORA | Data Intelligence", page_icon="🌌",
                   layout="wide", initial_sidebar_state="expanded")
st.markdown("""
<style>
.main {background: linear-gradient(135deg, #08111f 0%, #101d35 100%);}
[data-testid="stMetric"] {background: rgba(255,255,255,.06); padding: 16px; border-radius: 12px;}
h1, h2, h3 {letter-spacing: .4px;}
</style>
""", unsafe_allow_html=True)
st.title("🌌 AURORA DATA INTELLIGENCE")
st.caption("ETL • Data Quality • Business Intelligence • Anomaly Review")
st.sidebar.header("Data source")
uploaded = st.sidebar.file_uploader("Upload CSV or Excel", type=["csv", "xlsx", "xls"])
demo_path = ROOT / "data/raw/demo_orders.csv"
config = load_config()

@st.cache_data(show_spinner=False)
def load_demo(path, modified):
    return load_table(path)

try:
    if uploaded:
        raw = pd.read_csv(uploaded) if uploaded.name.lower().endswith(".csv") else pd.read_excel(uploaded)
    elif demo_path.exists():
        raw = load_demo(str(demo_path), demo_path.stat().st_mtime)
    else:
        st.info("No data found. Run: python generate_demo_data.py --rows 50000")
        st.stop()

    cleaned = clean_data(raw, config)
    data = flag_revenue_outliers(cleaned, config["anomaly"]["iqr_multiplier"])
    kpis = build_kpis(data)
    quality = profile_data(raw)

    a, b, c, d, e = st.columns(5)
    a.metric("Records", f"{kpis['records']:,}")
    b.metric("Revenue", f"₺{kpis['total_revenue']:,.2f}")
    c.metric("Units sold", f"{kpis['units_sold']:,}")
    d.metric("Regions", kpis["unique_regions"])
    e.metric("Completion", f"{kpis['completion_rate_pct']:.1f}%")

    st.divider()
    left, right = st.columns(2)
    with left:
        st.subheader("Revenue trend")
        trend = revenue_by_period(data)
        st.plotly_chart(px.line(trend, x="period", y="revenue", markers=True,
                                title="Monthly revenue"), use_container_width=True)
    with right:
        st.subheader("Revenue by region")
        regions = group_summary(data, "region")
        st.plotly_chart(px.bar(regions, x="region", y="revenue",
                               title="Regional performance"), use_container_width=True)

    left, right = st.columns(2)
    with left:
        st.subheader("Category mix")
        categories = group_summary(data, "category")
        st.plotly_chart(px.pie(categories, names="category", values="revenue",
                               title="Revenue share"), use_container_width=True)
    with right:
        st.subheader("Data quality")
        st.write(f"Raw rows: **{quality['row_count']:,}**")
        st.write(f"Duplicate rows: **{quality['duplicate_rows']:,}**")
        st.dataframe(pd.DataFrame({
            "Column": list(quality["missing_by_column"].keys()),
            "Missing": list(quality["missing_by_column"].values()),
            "Missing %": list(quality["missing_pct_by_column"].values())
        }), use_container_width=True, hide_index=True)

    st.subheader("Anomaly review queue")
    anomalies = data[data["revenue_outlier"]]
    st.caption("IQR flags are statistical review signals, not proof of wrongdoing.")
    st.dataframe(anomalies, use_container_width=True, hide_index=True)
    st.download_button("Download cleaned CSV", data.to_csv(index=False).encode("utf-8-sig"),
                       "aurora_cleaned_data.csv", "text/csv")
except Exception as exc:
    st.error(f"Could not process this dataset: {exc}")
    st.exception(exc)
