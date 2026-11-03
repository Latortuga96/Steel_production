"""Auditable daily furnace contributions and one-at-a-time scenario calculations.

Uses the project's industrial balance. When a daily site ceiling binds, steel
equivalents are attributed pro rata to each furnace's hot-metal contribution.
This is an accounting convention, not a measurement of separate steel streams.
"""

import calendar

import numpy as np
import pandas as pd

from .production import engineering_months, validate_parameters


def daily_contributions(parameters, split, start="2023-07-01", end="2024-01-01"):
    validate_parameters(parameters)
    days = pd.date_range(start, end, inclusive="left")
    boundary = pd.Timestamp(split) if split is not None else pd.Timestamp(end)
    if not pd.Timestamp(start) <= boundary <= pd.Timestamp(end):
        raise ValueError("Split must lie inside the study interval")
    p = parameters
    year_days = np.array([366 if calendar.isleap(day.year) else 365 for day in days])
    first_load = np.where(days < boundary, p["bf1_utilization_before"], p["bf1_utilization_after"])
    hm1 = p["bf1_hot_metal_capacity_tpy"] * first_load / year_days
    hm2 = p["bf2_hot_metal_capacity_tpy"] * p["bf2_utilization"] / year_days
    factor = p["metallic_to_crude_yield"] / (1 - p["scrap_fraction_of_metallic_charge"])
    raw1, raw2 = hm1 * factor, hm2 * factor
    ceiling = p["steelshop_crude_capacity_tpy"] * p["steelshop_availability"] / year_days
    raw_total = raw1 + raw2
    ratio = np.minimum(
        1.0, np.divide(ceiling, raw_total, out=np.ones_like(raw_total), where=raw_total > 0)
    )
    frame = pd.DataFrame(
        {
            "date": days,
            "month": days.strftime("%Y-%m"),
            "bf1_assumed_load": first_load,
            "bf2_assumed_load": p["bf2_utilization"],
            "bf1_hot_metal_tonnes": hm1,
            "bf2_hot_metal_tonnes": hm2,
            "bf1_raw_steel_equivalent_tonnes": raw1,
            "bf2_raw_steel_equivalent_tonnes": raw2,
            "daily_site_ceiling_tonnes": ceiling,
            "ceiling_allocation_factor": ratio,
            "bf1_crude_steel_equivalent_tonnes": raw1 * ratio,
            "bf2_crude_steel_equivalent_tonnes": raw2 * ratio,
            "total_crude_steel_tonnes": np.minimum(raw_total, ceiling),
        }
    )
    reference = engineering_months(p, split, start, end)
    monthly = frame.groupby("month").total_crude_steel_tonnes.sum()
    np.testing.assert_allclose(monthly, reference.crude_steel_tonnes, rtol=1e-12, atol=1e-7)
    np.testing.assert_allclose(
        frame.bf1_crude_steel_equivalent_tonnes + frame.bf2_crude_steel_equivalent_tonnes,
        frame.total_crude_steel_tonnes,
        rtol=1e-12,
        atol=1e-7,
    )
    return frame


def one_at_a_time(assumptions, split, date_bounds):
    specs = assumptions["parameters"]
    base = {name: float(spec["base"]) for name, spec in specs.items()}
    central = float(engineering_months(base, split).crude_steel_tonnes.sum())
    rows = []
    for key, spec in specs.items():
        outputs = []
        for setting in ["low", "high"]:
            parameters = dict(base)
            parameters[key] = float(spec[setting])
            outputs.append(float(engineering_months(parameters, split).crude_steel_tonnes.sum()))
        rows.append(
            {
                "parameter": key,
                "assumption_id": spec["id"],
                "kind": "industrial",
                "low_input": spec["low"],
                "central_input": spec["base"],
                "high_input": spec["high"],
                "output_at_low_tonnes": outputs[0],
                "output_at_high_tonnes": outputs[1],
                "central_output_tonnes": central,
                "minimum_output_tonnes": min(outputs),
                "maximum_output_tonnes": max(outputs),
                "span_tonnes": abs(outputs[1] - outputs[0]),
                "bounds_source": f"metadata/assumptions.yaml parameters.{key}",
            }
        )
    outputs = [
        float(engineering_months(base, date).crude_steel_tonnes.sum()) for date in date_bounds
    ]
    rows.append(
        {
            "parameter": "candidate_split_date",
            "assumption_id": "A10",
            "kind": "satellite_timing",
            "low_input": date_bounds[0],
            "central_input": split,
            "high_input": date_bounds[1],
            "output_at_low_tonnes": outputs[0],
            "output_at_high_tonnes": outputs[1],
            "central_output_tonnes": central,
            "minimum_output_tonnes": min(outputs),
            "maximum_output_tonnes": max(outputs),
            "span_tonnes": abs(outputs[1] - outputs[0]),
            "bounds_source": "project BF1 exploratory profile support_start/support_end; not a confidence interval",
        }
    )
    return pd.DataFrame(rows).sort_values("span_tonnes", ascending=False).reset_index(drop=True)
