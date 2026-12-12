import argparse
import logging
from src.aurora.pipeline import run_pipeline

def main():
    parser = argparse.ArgumentParser(description="Run the Aurora data pipeline.")
    parser.add_argument("--input", required=True, help="Path to CSV or Excel input.")
    parser.add_argument("--config", default=None, help="Optional YAML configuration.")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
    _, kpis, quality = run_pipeline(args.input, args.config)
    print("\nAURORA PIPELINE COMPLETED")
    print("KPI SUMMARY:", kpis)
    print("QUALITY PROFILE:", quality)

if __name__ == "__main__":
    main()
