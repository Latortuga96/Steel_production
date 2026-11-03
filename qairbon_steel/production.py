"""Compute crude-steel scenarios from hot-metal capacity and metallic balance.

Nothing here fits tonnes to reflectance or forces the reported annual total.
Every numeric production output is conditional on the separate assumption ledger.
"""

import calendar

import pandas as pd


def validate_parameters(p):
    for name in [
        "bf1_hot_metal_capacity_tpy",
        "bf2_hot_metal_capacity_tpy",
        "steelshop_crude_capacity_tpy",
    ]:
        if p[name] <= 0:
            raise ValueError(f"{name} must be positive")
    for name in [
        "bf1_utilization_before",
        "bf1_utilization_after",
        "bf2_utilization",
        "metallic_to_crude_yield",
        "steelshop_availability",
    ]:
        if not 0 <= p[name] <= 1:
            raise ValueError(f"{name} must be between zero and one")
    if not 0 <= p["scrap_fraction_of_metallic_charge"] < 1:
        raise ValueError("Scrap fraction must be in [0,1)")
    if p["bf1_utilization_after"] > p["bf1_utilization_before"]:
        raise ValueError("Lower-state utilization exceeds higher-state utilization")


def engineering_months(parameters, change_date, start="2023-07-01", end="2024-01-01"):
    validate_parameters(parameters)
    p = parameters
    split = pd.Timestamp(change_date) if change_date else pd.Timestamp(end)
    if not pd.Timestamp(start) <= split <= pd.Timestamp(end):
        raise ValueError("Scenario split must lie within study interval")
    rows = []
    for month in pd.date_range(start, end, freq="MS", inclusive="left"):
        stop = month + pd.offsets.MonthBegin(1)
        days = (stop - month).days
        year_days = 366 if calendar.isleap(month.year) else 365
        high_days = max(0, min(days, (split - month).days))
        low_days = days - high_days
        hm1 = (
            p["bf1_hot_metal_capacity_tpy"]
            / year_days
            * (high_days * p["bf1_utilization_before"] + low_days * p["bf1_utilization_after"])
        )
        hm2 = p["bf2_hot_metal_capacity_tpy"] / year_days * days * p["bf2_utilization"]
        total_metallic_charge = (hm1 + hm2) / (1 - p["scrap_fraction_of_metallic_charge"])
        crude_from_charge = total_metallic_charge * p["metallic_to_crude_yield"]
        shop_ceiling = (
            p["steelshop_crude_capacity_tpy"] / year_days * days * p["steelshop_availability"]
        )
        # Cap each regime separately: spare capacity after the split cannot
        # recover upstream metal lost to the ceiling before the split.
        conversion = p["metallic_to_crude_yield"] / (1 - p["scrap_fraction_of_metallic_charge"])
        daily_ceiling = shop_ceiling / days
        before = (
            (
                p["bf1_hot_metal_capacity_tpy"] * p["bf1_utilization_before"]
                + p["bf2_hot_metal_capacity_tpy"] * p["bf2_utilization"]
            )
            / year_days
            * conversion
        )
        after = (
            (
                p["bf1_hot_metal_capacity_tpy"] * p["bf1_utilization_after"]
                + p["bf2_hot_metal_capacity_tpy"] * p["bf2_utilization"]
            )
            / year_days
            * conversion
        )
        crude = high_days * min(before, daily_ceiling) + low_days * min(after, daily_ceiling)
        # If the downstream ceiling binds, excess iron is not claimed as steel output.
        rows.append(
            {
                "month": month.strftime("%Y-%m"),
                "calendar_days": days,
                "bf1_higher_regime_days_assumed": high_days,
                "bf1_lower_regime_days_assumed": low_days,
                "bf1_hot_metal_tonnes_scenario": hm1,
                "bf2_hot_metal_tonnes_scenario": hm2,
                "scrap_charge_tonnes_scenario": total_metallic_charge - (hm1 + hm2),
                "steel_from_charge_tonnes": crude_from_charge,
                "steelshop_ceiling_tonnes": shop_ceiling,
                "crude_steel_tonnes": crude,
                "steelshop_ceiling_binding": bool(crude < crude_from_charge - 1e-7),
            }
        )
    return pd.DataFrame(rows)


def build_production(assumptions, changes, sensitivity, activity, config, observations):
    specs = assumptions["parameters"]
    base = {name: float(spec["base"]) for name, spec in specs.items()}
    low = {name: float(spec["low"]) for name, spec in specs.items()}
    high = {name: float(spec["high"]) for name, spec in specs.items()}
    change = changes["bf1"].get("change_date")
    if not change or changes["bf1"].get("direction") != "decrease":
        change = None  # Base becomes conditional no-change when no decreasing candidate exists.
    dates = [change] if change else []
    for key in ["support_start", "support_end"]:
        value = changes["bf1"].get(key)
        if value:
            dates.append(value)
    dates.extend(
        sensitivity.loc[
            (sensitivity.facility == "bf1") & (sensitivity.direction == "decrease"), "change_date"
        ].dropna()
    )
    earliest = min(dates) if dates else config["start"]
    cases = [("low", low, earliest), ("base", base, change), ("high_no_bf1_reduction", high, None)]
    details = []
    for name, p, split in cases:
        d = engineering_months(p, split, config["start"], config["end_exclusive"])
        d["scenario"] = name
        d["split_date_assumed"] = split or "no reduction"
        details.append(d)
    details = pd.concat(details, ignore_index=True)
    main = details[details.scenario == "base"].copy()
    lows = details.groupby("month").crude_steel_tonnes.min()
    highs = details.groupby("month").crude_steel_tonnes.max()
    ids = ";".join([spec["id"] for spec in specs.values()] + ["A10"])
    rows = []
    for r in main.itertuples():
        a = activity[(activity.month == r.month) & activity.facility.isin(["bf1", "bf2"])]
        month_obs = observations[
            observations.facility.isin(["bf1", "bf2"]) & observations.date.str.startswith(r.month)
        ]
        counts = int(month_obs.groupby("date").usable.all().sum())
        rows.append(
            {
                "month": r.month,
                "estimate_tonnes": r.crude_steel_tonnes,
                "low_tonnes": lows[r.month],
                "high_tonnes": highs[r.month],
                "method": "scenario",
                "observation_count": counts,
                "clear_coverage_fraction": float(a.clear_pixel_coverage_fraction.mean()),
                "assumptions_ids": ids,
                "state_inference": "conditional higher/lower BF1 proxy; BF2 ongoing activity assumption",
                "uncertainty_note": (
                    "No jointly usable BF observations this month; conditional scenario only. "
                    if counts == 0
                    else ""
                )
                + "Conditional engineering envelope; no monthly labels; high includes no BF1 reduction; not a confidence interval.",
            }
        )
    monthly = pd.DataFrame(rows)
    base_total = float(main.crude_steel_tonnes.sum())
    tornado = []
    for parameter, spec in specs.items():
        totals = []
        for setting in ["low", "high"]:
            p = base.copy()
            p[parameter] = float(spec[setting])
            totals.append(float(engineering_months(p, change).crude_steel_tonnes.sum()))
        tornado.append(
            {
                "parameter": parameter.replace("_", " "),
                "assumption_id": spec["id"],
                "base_output_tonnes": base_total,
                "low_output_tonnes": min(totals),
                "high_output_tonnes": max(totals),
                "span_tonnes": max(totals) - min(totals),
            }
        )
    totals = [
        float(engineering_months(base, day).crude_steel_tonnes.sum()) for day in [earliest, None]
    ]
    tornado.append(
        {
            "parameter": "BF1 regime timing / no reduction",
            "assumption_id": "A10",
            "base_output_tonnes": base_total,
            "low_output_tonnes": min(totals),
            "high_output_tonnes": max(totals),
            "span_tonnes": max(totals) - min(totals),
        }
    )
    summary = {
        "method": "conditional engineering scenario",
        "base_h2_tonnes": base_total,
        "low_h2_tonnes": float(details[details.scenario == "low"].crude_steel_tonnes.sum()),
        "high_h2_tonnes": float(
            details[details.scenario == "high_no_bf1_reduction"].crude_steel_tonnes.sum()
        ),
        "base_split": change,
        "low_split": earliest,
        "high_split": "no reduction",
        "annual_output_not_fitted_tonnes": assumptions["annual_plausibility"][
            "crude_steel_2023_tonnes"
        ],
        "annual_context_only": "Annual total is not a monthly target or validation label; no H1 production estimate was fitted.",
        "absolute_tonnage_accuracy": "unidentifiable without independent production/utilization labels",
        "base_parameters": base,
    }
    return monthly, details, pd.DataFrame(tornado), summary
