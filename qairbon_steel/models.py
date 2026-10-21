"""Compare capacity-only and optical-state-conditioned engineering scenarios.

All loads and optical-to-operating-state mappings are assumptions. No output
labels enter this module. The daily support rule never bridges a long gap.
"""

import calendar
import json

import numpy as np
import pandas as pd

from .common import write_json


def daily_evidence(states, config):
    days = pd.date_range(
        config["start"], config["end_exclusive"], inclusive="left", freq="D"
    ) + pd.Timedelta(hours=12)
    frame = pd.DataFrame({"date": days})
    for unit in ["bf1", "bf2"]:
        valid = states[
            (states.facility == unit) & states.high_anomaly_probability.notna()
        ].sort_values("date")
        date = pd.to_datetime(valid.date)
        probability = []
        supported = []
        for day in days:
            gaps = np.abs((date - day).dt.total_seconds().to_numpy()) / 86400
            use = (
                len(gaps) > 0
                and gaps.min() <= config["production_models"]["max_support_distance_days"]
            )
            probability.append(
                float(valid.iloc[int(np.argmin(gaps))].high_anomaly_probability) if use else np.nan
            )
            supported.append(bool(use))
        frame[unit + "_probability"] = probability
        frame[unit + "_supported"] = supported
    frame["month"] = frame.date.dt.strftime("%Y-%m")
    return frame


def mass_balance(hot_metal, scrap_fraction, yield_fraction, ceiling):
    """Total metallic input = hot metal + scrap; yield excludes process losses."""
    if (
        np.any(np.asarray(hot_metal) < 0)
        or not 0 <= scrap_fraction < 1
        or not 0 < yield_fraction <= 1
        or np.any(np.asarray(ceiling) < 0)
    ):
        raise ValueError("Invalid metallic mass balance inputs")
    charge = np.asarray(hot_metal) / (1 - scrap_fraction)
    return np.minimum(charge * yield_fraction, ceiling)


def compare_models(states, observations, assumptions, config):
    settings = config["production_models"]
    spec = assumptions["parameters"]
    evidence = daily_evidence(states, config)
    evidence.to_csv(config["output_dir"] / "daily_state_support.csv", index=False)
    rows = []
    monthly = []
    uncertainty = []
    rng = np.random.default_rng(42)
    split_estimates = pd.read_csv(config["output_dir"] / "monthly_production.csv")
    draws = 1000
    samples = {
        k: rng.triangular(float(v["low"]), float(v["base"]), float(v["high"]), draws)
        for k, v in spec.items()
    }
    for month, d in evidence.groupby("month", sort=True):
        day_count = len(d)
        year = int(month[:4])
        year_days = 366 if calendar.isleap(year) else 365
        scenarios = {}
        probs = {}
        for scenario, setting in [("low", "low"), ("central", "base"), ("high", "high")]:
            parameters = {k: float(v[setting]) for k, v in spec.items()}
            ps = []
            for unit in ["bf1", "bf2"]:
                p = d[unit + "_probability"].to_numpy(float, copy=True)
                missing = ~np.isfinite(p)
                p[missing] = {
                    "low": 0.0,
                    "central": settings["unobserved_state_probability"],
                    "high": 1.0,
                }[scenario]
                delta = settings["state_probability_stress"]
                if scenario == "low":
                    p = np.maximum(0, p - delta)
                if scenario == "high":
                    p[:] = 1.0  # Explicit no-reduction/undetected-active stress.
                ps.append(p)
            probability = {u: float(p.mean()) for u, p in zip(["bf1", "bf2"], ps)}
            probs[scenario] = probability
            c1 = parameters["bf1_hot_metal_capacity_tpy"]
            c2 = parameters["bf2_hot_metal_capacity_tpy"]
            load = parameters["bf1_utilization_before"]
            idle = parameters["bf1_utilization_after"]
            hm1 = c1 / year_days * (ps[0] * load + (1 - ps[0]) * idle)
            hm2 = c2 / year_days * ps[1] * parameters["bf2_utilization"]
            ceiling = (
                parameters["steelshop_crude_capacity_tpy"]
                / year_days
                * parameters["steelshop_availability"]
            )
            # Apply downstream ceiling per day before aggregating, not after.
            tonnes = float(
                mass_balance(
                    hm1 + hm2,
                    parameters["scrap_fraction_of_metallic_charge"],
                    parameters["metallic_to_crude_yield"],
                    ceiling,
                ).sum()
            )
            scenarios[scenario] = tonnes
            rows.append(
                {
                    "model": "M1",
                    "month": month,
                    "scenario": scenario,
                    "crude_steel_tonnes": tonnes,
                    "hot_metal_tonnes": float((hm1 + hm2).sum()),
                    "steelshop_ceiling_tonnes": ceiling * day_count,
                    "asset_state_probs": json.dumps(probability, sort_keys=True),
                    "calibration_status": "uncalibrated conditional optical-to-operating-state mapping",
                }
            )
            utilization = settings["m0_utilization_" + scenario]
            rows.append(
                {
                    "model": "M0",
                    "month": month,
                    "scenario": scenario,
                    "crude_steel_tonnes": settings["site_capacity_tpy"]
                    / year_days
                    * day_count
                    * utilization,
                    "hot_metal_tonnes": np.nan,
                    "steelshop_ceiling_tonnes": settings["site_capacity_tpy"]
                    / year_days
                    * day_count,
                    "asset_state_probs": "{}",
                    "calibration_status": "capacity-only assumed utilization; no satellite inputs",
                }
            )
        obs = observations[
            (observations.facility.isin(["bf1", "bf2"])) & observations.date.str.startswith(month)
        ]
        split = split_estimates[split_estimates.month == month].iloc[0]
        for scenario, column in [
            ("low", "low_tonnes"),
            ("central", "estimate_tonnes"),
            ("high", "high_tonnes"),
        ]:
            rows.append(
                {
                    "model": "M1_split",
                    "month": month,
                    "scenario": scenario,
                    "crude_steel_tonnes": float(split[column]),
                    "hot_metal_tonnes": np.nan,
                    "steelshop_ceiling_tonnes": np.nan,
                    "asset_state_probs": "{}",
                    "calibration_status": "conditional higher/lower load at imagery-only split; not calibrated",
                }
            )
        scenarios["central"] = float(split.estimate_tonnes)
        # Include uncertainty about what the optical state means industrially:
        # a lower proxy can mean reduced throughput despite persistent hot activity.
        scenarios["low"] = min(scenarios["low"], float(split.low_tonnes))
        scenarios["high"] = max(scenarios["high"], float(split.high_tonnes))
        joint = obs.groupby("date").usable.all()
        valid_dates = pd.to_datetime(joint[joint].index)
        start = pd.Timestamp(month)
        end = start + pd.offsets.MonthBegin(1)
        # Boundary-inclusive gap prevents hiding unobserved month edges.
        gaps = (
            np.diff(
                np.sort(
                    np.concatenate([[start.value], valid_dates.as_unit("ns").asi8, [end.value]])
                )
            )
            / 86400e9
        )
        coverage = int(joint.sum())
        flags = [
            "uncalibrated_tonnage",
            "conditional_load_and_state_mapping",
            "capacity_2023_unverified",
            "high_capacity_4.6Mt_exceeds_provisional_4.0Mt_reference_not_its_own_ceiling",
        ]
        unknown = (~d.bf1_supported | ~d.bf2_supported).sum()
        if unknown:
            flags.append(f"{unknown}_days_without_nearby_joint_evidence")
        if not coverage:
            flags.append("no_joint_observations")
        monthly.append(
            {
                "month": month,
                "days": day_count,
                "site_capacity_tpy": settings["site_capacity_tpy"],
                "capacity_source_id": settings["capacity_source_id"],
                "asset_state_probs": json.dumps(
                    {
                        "bf1_optical_high": probs["central"]["bf1"],
                        "bf2_optical_high": probs["central"]["bf2"],
                        "bf1_operation": None,
                        "bf2_operation": None,
                    },
                    sort_keys=True,
                ),
                "observed_swir_activity": json.dumps(
                    {
                        u: float(
                            obs.loc[
                                (obs.facility == u) & obs.usable, "topk_background_excess"
                            ].median()
                        )
                        if obs.loc[(obs.facility == u) & obs.usable, "topk_background_excess"]
                        .notna()
                        .any()
                        else None
                        for u in ["bf1", "bf2"]
                    },
                    sort_keys=True,
                ),
                "valid_scenes": coverage,
                "cloud_gap_days": float(gaps.max()),
                **{
                    "estimated_utilization_" + s: scenarios[s]
                    / (settings["site_capacity_tpy"] / year_days * day_count)
                    for s in scenarios
                },
                **{"estimated_steel_tonnes_" + s: value for s, value in scenarios.items()},
                "estimate_type": "conditional_engineering_scenario",
                "calibration_status": "not_calibrated_no_monthly_labels",
                "assumptions": "A01-A10; primary conditional higher/lower load at imagery-only split; optical probabilities do not measure operation; envelope includes unvalidated optical-to-operation mapping and all-active stress",
                "qa_flags": ";".join(flags),
            }
        )
        # Jointly propagate assumed parameter distributions. These are prior
        # predictive scenario quantiles, not calibrated credible intervals.
        base_prob = np.array([probs["central"]["bf1"], probs["central"]["bf2"]])
        state_shift = rng.uniform(-0.25, 0.25, (2, draws))
        p = np.clip(base_prob[:, None] + state_shift, 0, 1)
        hm1 = (
            samples["bf1_hot_metal_capacity_tpy"]
            / year_days
            * day_count
            * (
                p[0] * samples["bf1_utilization_before"]
                + (1 - p[0]) * samples["bf1_utilization_after"]
            )
        )
        hm2 = (
            samples["bf2_hot_metal_capacity_tpy"]
            / year_days
            * day_count
            * p[1]
            * samples["bf2_utilization"]
        )
        output = np.minimum(
            (hm1 + hm2)
            / (1 - samples["scrap_fraction_of_metallic_charge"])
            * samples["metallic_to_crude_yield"],
            samples["steelshop_crude_capacity_tpy"]
            / year_days
            * day_count
            * samples["steelshop_availability"],
        )
        uncertainty.append(
            {
                "month": month,
                "draws": draws,
                "scenario_q10_tonnes": float(np.quantile(output, 0.1)),
                "scenario_q50_tonnes": float(np.quantile(output, 0.5)),
                "scenario_q90_tonnes": float(np.quantile(output, 0.9)),
                "status": "diagnostic optical-to-operation assumed-prior propagation, not primary-model credible interval; monthly-mean approximation",
                "unknown_support_days": int(unknown),
            }
        )
    result = pd.DataFrame(monthly)
    result.to_csv(config["output_dir"] / "monthly_production_estimates.csv", index=False)
    pd.DataFrame(rows).to_csv(config["output_dir"] / "model_comparison.csv", index=False)
    pd.DataFrame(uncertainty).to_csv(
        config["output_dir"] / "uncertainty_propagation.csv", index=False
    )
    write_json(
        config["output_dir"] / "calibration_assessment.json",
        {
            "M0": "capacity-only prior; no satellite data and no fitted production data",
            "M1": "diagnostic conditional optical-to-operation mapping; persistent heat conflicts with documented BF1 idling, so rejected as primary tonnage scenario",
            "primary_model": "M1_split: conditional lower load after satellite-only BF1 proxy change; month corroboration, not blind validation",
            "M2": "not fitted: no matched full-year satellite features and compatible training production labels",
            "annual_2023_used_in_fitting": False,
            "monthly_accuracy_metrics": None,
            "uncertainty_components": {
                "radiometry": "feature/mask/registration ablations",
                "sampling": "valid fractions/gaps and nearest-view support; unknown state stress",
                "classification": "fixed emissions/dwell and state-probability stress, not calibrated",
                "conditional_load": "analyst 0.55-0.90 active loads",
                "capacity": "unverified historical equipment and chain ratings",
                "conversion": "scrap/yield and BOF ceiling scenarios",
                "boundary": "annual corporate unit includes downstream Saint-Chely; no monthly site labels",
            },
        },
    )
    return result
