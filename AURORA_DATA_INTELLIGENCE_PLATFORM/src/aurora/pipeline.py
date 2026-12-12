import logging
from pathlib import Path
from .config import load_config, resolve_path
from .ingestion import load_table
from .quality import validate_schema, profile_data, clean_data
from .analytics import build_kpis
from .anomaly import flag_revenue_outliers
from .storage import save_dataframe
from .reporting import write_json, export_excel

logger = logging.getLogger("aurora")

def run_pipeline(input_path, config_path=None):
    """Run ingestion -> validation -> cleaning -> analytics -> persistence -> export."""
    config = load_config(config_path)
    raw = load_table(input_path)
    validate_schema(raw, config["data"]["required_columns"])
    quality = profile_data(raw)
    cleaned = clean_data(raw, config)
    reviewed = flag_revenue_outliers(
        cleaned, config.get("anomaly", {}).get("iqr_multiplier", 1.5)
    )
    kpis = build_kpis(reviewed)

    processed_path = resolve_path("data/processed/cleaned_data.csv")
    processed_path.parent.mkdir(parents=True, exist_ok=True)
    reviewed.to_csv(processed_path, index=False, encoding="utf-8-sig")

    write_json(quality, resolve_path("reports/data_quality.json"))
    write_json(kpis, resolve_path("reports/kpi_summary.json"))
    reviewed.loc[reviewed["revenue_outlier"]].to_csv(
        resolve_path("reports/anomaly_flags.csv"), index=False, encoding="utf-8-sig"
    )
    export_excel(reviewed, kpis, quality, resolve_path("reports/aurora_report.xlsx"))
    save_dataframe(reviewed, resolve_path(config["storage"]["database_path"]))
    logger.info("Pipeline completed: %s rows processed", len(reviewed))
    return reviewed, kpis, quality
