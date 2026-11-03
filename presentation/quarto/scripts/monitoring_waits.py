"""Count waits for eight future joint BF observations, with right censoring.

This measures data availability, not the delay or accuracy of an online alert.
Run after the original analysis: python presentation/quarto/scripts/monitoring_waits.py
"""

import argparse
import json
from pathlib import Path

import pandas as pd


def main():
    root = Path(__file__).resolve().parents[3]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--observations", type=Path, default=root / "outputs/observations.csv")
    args = parser.parse_args()
    observations = pd.read_csv(args.observations)
    joint = observations[observations.facility.isin(["bf1", "bf2"])].groupby("date").usable.all()
    dates = pd.DatetimeIndex(pd.to_datetime(joint[joint].index)).sort_values()
    rows = []
    for start in pd.date_range("2023-07-01", "2023-12-31"):
        future = dates[dates >= start]
        rows.append(
            {
                "start": start.date().isoformat(),
                "eighth_observation": future[7].isoformat() if len(future) >= 8 else None,
                "wait_days": (future[7] - start).total_seconds() / 86400
                if len(future) >= 8
                else None,
                "right_censored": len(future) < 8,
            }
        )
    frame = pd.DataFrame(rows)
    waits = frame.wait_days.dropna()
    summary = {
        "source": "Original supplied-image run; joint BF1/BF2 QA dates",
        "required_future_views": 8,
        "uncensored_starts": len(waits),
        "right_censored_starts": int(frame.right_censored.sum()),
        "median_days": float(waits.median()),
        "p90_days": float(waits.quantile(0.9)),
        "max_observed_days": float(waits.max()),
        "interpretation": "Observation-collection waits, not measured detector latency; tail is censored.",
    }
    out = Path(__file__).resolve().parents[1] / "data"
    frame.to_csv(out / "monitoring_waits.csv", index=False)
    (out / "monitoring_waits_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
