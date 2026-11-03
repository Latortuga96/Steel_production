"""Explicit H1 engineering extension; the annual reported total is not an input."""

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]


def assumed_h1(parameters, restart):
    days = pd.date_range("2023-01-01", "2023-06-30", freq="D")
    p = parameters
    bf1 = np.full(len(days), p["bf1_hot_metal_capacity_tpy"] * p["bf1_utilization_before"] / 365)
    bf2 = (days >= pd.Timestamp(restart)).astype(float) * p["bf2_hot_metal_capacity_tpy"] * p["bf2_utilization"] / 365
    uncapped = (bf1 + bf2) * p["metallic_to_crude_yield"] / (1 - p["scrap_fraction_of_metallic_charge"])
    ceiling = p["steelshop_crude_capacity_tpy"] * p["steelshop_availability"] / 365
    return pd.DataFrame({"date": days.strftime("%Y-%m-%d"), "month": days.strftime("%Y-%m"), "total_crude_steel_tonnes": np.minimum(uncapped, ceiling), "basis": "H1 assumed loads and reported restart month; day assumed"})


def build_annual_extension():
    assumption_path = ROOT / "metadata/assumptions.yaml"
    h2_path = HERE / "data/final/daily_furnace_contributions.csv"
    parameters = {key: float(value["base"]) for key, value in yaml.safe_load(assumption_path.read_text())["parameters"].items()}
    h2 = pd.read_csv(h2_path)[["date", "month", "total_crude_steel_tonnes"]]
    assert len(h2) == 184 and h2.date.iloc[0] == "2023-07-01" and h2.date.iloc[-1] == "2023-12-31"
    h2["basis"] = "Original H2 satellite-timed conditional scenario; unchanged"
    h1 = assumed_h1(parameters, "2023-04-01")
    daily = pd.concat([h1, h2], ignore_index=True)
    assert len(daily) == 365 and daily.date.is_unique
    monthly = daily.groupby(["month", "basis"], as_index=False).total_crude_steel_tonnes.sum()
    h1_total, h2_total = float(h1.total_crude_steel_tonnes.sum()), float(h2.total_crude_steel_tonnes.sum())
    full_year = h1_total + h2_total
    # Independent closed-form check for the nonbinding central H1 case.
    conversion = parameters["metallic_to_crude_yield"] / (1 - parameters["scrap_fraction_of_metallic_charge"])
    expected_h1 = (181 * parameters["bf1_hot_metal_capacity_tpy"] * parameters["bf1_utilization_before"] + 91 * parameters["bf2_hot_metal_capacity_tpy"] * parameters["bf2_utilization"]) / 365 * conversion
    np.testing.assert_allclose(h1_total, expected_h1, rtol=1e-12)
    np.testing.assert_allclose(monthly.total_crude_steel_tonnes.sum(), full_year, rtol=1e-12)
    scenarios = [{"bf2_restart_assumed": day.strftime("%Y-%m-%d"), "annual_tonnes": float(assumed_h1(parameters, day).total_crude_steel_tonnes.sum()) + h2_total} for day in pd.date_range("2023-04-01", "2023-04-30")]
    summary = {
        "scope": "Post-hoc conditional annual engineering extension, not a full-year satellite prediction or independent validation",
        "annual_report_used_as_numeric_input": False,
        "central_bf2_restart_assumed": "2023-04-01",
        "h1_assumptions": "BF1 75% throughout Jan-Jun; BF2 0% Jan-Mar and 75% from assumed restart; same capacities, scrap, yield and daily site cap as original H2 model",
        "h1_tonnes": h1_total, "h2_tonnes_unchanged": h2_total, "annual_tonnes": full_year,
        "daily_rows": len(daily), "monthly_rows": len(monthly),
        "april_restart_timing_min_tonnes": min(row["annual_tonnes"] for row in scenarios),
        "april_restart_timing_max_tonnes": max(row["annual_tonnes"] for row in scenarios),
        "timing_scenarios": scenarios,
        "limitations": ["H1 has no satellite timing in this extension", "Restart month is reported; exact day and loads are assumed", "Assumptions were considered with annual output already known; agreement is not blind validation", "Reporting-unit/site boundaries may differ", "Timing-only range, not a confidence or prediction-error interval"],
        "source_sha256": {str(path.relative_to(ROOT)).replace("\\", "/"): hashlib.sha256(path.read_bytes()).hexdigest() for path in [assumption_path, h2_path]},
    }
    daily.to_csv(HERE / "data/annual_extension_daily.csv", index=False)
    monthly.to_csv(HERE / "data/annual_extension_monthly.csv", index=False)
    (HERE / "data/annual_extension_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


if __name__ == "__main__":
    result = build_annual_extension()
    print(json.dumps({key: result[key] for key in ["h1_tonnes", "h2_tonnes_unchanged", "annual_tonnes", "april_restart_timing_min_tonnes", "april_restart_timing_max_tonnes", "annual_report_used_as_numeric_input"]}, indent=2))
