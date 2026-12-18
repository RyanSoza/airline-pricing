"""Median fare by days until departure for a single route

Usage: uv run scripts/fare_curve.py data/itineraries.parquet LAX JFX figures/lax_jfk.png
"""

import sys
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt

QUERY = """
        SELECT date_diff('day', CAST(searchDate AS DATE), CAST(flightDate AS DATE)) AS days_out,
            median(totalFare) AS median_fare,
            quantile_cont(totalFare, 0.1) AS p10,
            quantile_cont(totalFare, 0.9) AS p90,
            count(*) AS quotes
        FROM read_parquet(?)
        WHERE startingAirport = ? and destinationAirport = ? AND isNonStop
        GROUP BY days_out
        HAVING count(*) >= 30
        ORDER BY days_out
        """

def fare_curve(path: str, origin: str, destination: str):
    if not path.endswith(".parquet"):
        raise ValueError(f'input file must be .parquet, got {Path(path).suffix}')
    return duckdb.execute(QUERY, [path, origin, destination]).df()

def main():
    path, origin, destination, out = sys.argv[1:5]
    curve = fare_curve(path, origin, destination)
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.fill_between(curve["days_out"], curve["p10"], curve["p90"], alpha=0.15, lw=0)
    ax.plot(curve["days_out"], curve["median_fare"], lw=2)
    ax.invert_xaxis()
    ax.set_xlabel('Days before departure')
    ax.set_ylabel("Fare, USD (median and 10th-90th percentile)")
    ax.set_title(f"{origin}-{destination} nonstop fares by days until departure", loc="left")
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=150, bbox_inches="tight")
    print(curve.head(10).to_string(index=False))

if __name__ == "__main__":
    main()