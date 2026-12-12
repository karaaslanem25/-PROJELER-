import argparse
from pathlib import Path
import numpy as np
import pandas as pd

def generate(rows=50000, seed=42):
    """Generate deterministic synthetic order data for demos and testing."""
    rng = np.random.default_rng(seed)
    start = pd.Timestamp("2023-01-01")
    dates = start + pd.to_timedelta(rng.integers(0, 1095, rows), unit="D")
    dates = dates + pd.to_timedelta(rng.integers(0, 86400, rows), unit="s")
    categories = np.array(["Electronics", "Home", "Fashion", "Books", "Sports"])
    regions = np.array(["Marmara", "Aegean", "Central Anatolia", "Mediterranean",
                        "Black Sea", "Eastern Anatolia", "Southeastern Anatolia"])
    df = pd.DataFrame({
        "order_id": [f"AUR-{i:08d}" for i in range(1, rows + 1)],
        "order_date": dates,
        "region": rng.choice(regions, rows),
        "category": rng.choice(categories, rows, p=[.22, .20, .27, .13, .18]),
        "quantity": rng.integers(1, 8, rows),
        "unit_price": np.round(rng.lognormal(5.0, .7, rows), 2),
        "status": rng.choice(["completed", "pending", "cancelled"], rows, p=[.82, .10, .08])
    })
    # Add a small number of realistic quality issues for pipeline demonstrations.
    if rows >= 100:
        df.loc[rng.choice(rows, max(1, rows // 200), replace=False), "region"] = None
    return df

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", type=int, default=50000)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    if args.rows < 1:
        raise SystemExit("--rows must be at least 1")
    output = Path("data/raw/demo_orders.csv")
    output.parent.mkdir(parents=True, exist_ok=True)
    generate(args.rows, args.seed).to_csv(output, index=False, encoding="utf-8-sig")
    print(f"Created {output} with {args.rows:,} synthetic rows.")
