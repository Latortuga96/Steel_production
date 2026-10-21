"""Test sensitivity to masks, sampling, geometry and seasonal confounding."""

from copy import deepcopy
from itertools import product

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from .common import write_json
from .features import extract
from .preprocess import load_scenes
from .temporal import detect_change


def run_sensitivity(scenes, facilities, config):
    settings = config["sensitivity"]
    rows = []
    for buffer in settings["buffers_m"]:
        alternate = (
            scenes
            if buffer == config["features"]["buffer_m"]
            else load_scenes(config, facilities, buffer)
        )
        for cloud, clear in product(settings["cloud_buffers"], settings["min_clear_fractions"]):
            c = deepcopy(config)
            c["preprocess"]["cloud_buffer_pixels"] = cloud
            c["features"]["min_clear_fraction"] = clear
            obs = extract(alternate, c)
            for feature in settings["features"]:
                fit, _ = detect_change(
                    obs[obs.facility == "bf1"], feature, c["temporal"], permutations=False
                )
                rows.append(
                    {
                        "facility": "bf1",
                        "kind": "grid",
                        "buffer_m": buffer,
                        "cloud_buffer": cloud,
                        "min_clear_fraction": clear,
                        "b12_threshold": c["features"]["b12_threshold"],
                        **fit,
                    }
                )
    for threshold in settings["feature_thresholds"]:
        c = deepcopy(config)
        c["features"]["b12_threshold"] = threshold
        obs = extract(scenes, c)
        fit, _ = detect_change(
            obs[obs.facility == "bf1"], "hot_fraction", c["temporal"], permutations=False
        )
        rows.append(
            {
                "facility": "bf1",
                "kind": "hot_threshold",
                "buffer_m": 40,
                "cloud_buffer": 1,
                "min_clear_fraction": 0.8,
                "b12_threshold": threshold,
                **fit,
            }
        )
    if settings["extra_plateau_check"]:
        c = deepcopy(config)
        c["preprocess"]["exclude_upper_plateau"] = True
        obs = extract(scenes, c)
        fit, _ = detect_change(
            obs[obs.facility == "bf1"],
            c["temporal"]["primary_feature"],
            c["temporal"],
            permutations=False,
        )
        rows.append(
            {
                "facility": "bf1",
                "kind": "upper_plateau_excluded",
                "buffer_m": 40,
                "cloud_buffer": 1,
                "min_clear_fraction": 0.8,
                "b12_threshold": 0.3,
                **fit,
            }
        )
    return pd.DataFrame(rows)


def temporal_checks(obs, config):
    d = obs[obs.facility == "bf1"].copy()
    feature = config["temporal"]["primary_feature"]
    rows = []
    for month in sorted(d.date.str[:7].unique()):
        fit, _ = detect_change(
            d[~d.date.str.startswith(month)], feature, config["temporal"], permutations=False
        )
        rows.append({"check": "leave_one_month_out", "omitted": month, **fit})
    valid = d[d.usable & d[feature].notna()].sort_values("date").reset_index(drop=True)
    for fold in [0, 1]:
        train = valid.iloc[fold::2]
        heldout = valid.iloc[1 - fold :: 2]
        fit, _ = detect_change(train, feature, config["temporal"], permutations=False)
        split = fit.get("change_date")
        if split:
            early = heldout[heldout.date < split][feature]
            late = heldout[heldout.date >= split][feature]
            fit["heldout_median_before"] = float(early.median()) if len(early) else np.nan
            fit["heldout_median_after"] = float(late.median()) if len(late) else np.nan
            fit["heldout_n"] = len(heldout)
        rows.append({"check": "alternating_date_holdout", "omitted": f"fold {1 - fold}", **fit})
    for size in [1, 2, 4, 8]:
        settings = deepcopy(config["temporal"])
        settings["permutation_block_size"] = size
        fit, _ = detect_change(d, feature, settings)
        rows.append({"check": "permutation_block_size", "omitted": str(size), **fit})
    return pd.DataFrame(rows)


def confounding_checks(obs, config):
    rows = []
    feature = config["temporal"]["primary_feature"]
    for unit, d in obs.groupby("facility"):
        d = d.copy()
        d["acquisition_month"] = pd.to_datetime(d.date).dt.month
        for variable in [
            "background_swir_difference",
            "blue_median",
            "ndvi_median",
            "cloud_fraction",
            "acquisition_month",
        ]:
            a = d[[feature, variable]].dropna()
            statistic = (
                spearmanr(a[feature], a[variable])
                if len(a) > 3 and a[variable].nunique() > 1 and a[feature].nunique() > 1
                else (np.nan, np.nan)
            )
            rows.append(
                {
                    "facility": unit,
                    "comparison": variable,
                    "n": len(a),
                    "spearman_rho": float(statistic[0]),
                    "note": "Exploratory association; shared season/processing can confound inference.",
                }
            )
    return pd.DataFrame(rows)


def feature_ablation(scenes, observations, config):
    """Competing indices and geometry perturbations without operational labels."""
    from .spatial import shifted_scenes

    rows = []
    for unit, d in observations.groupby("facility"):
        for feature in [
            "b11_q95",
            "b12_q95",
            "normalized_swir_median",
            "normalized_swir_reverse",
            "normalized_swir_q95",
            "topk_background_excess",
            "robust_background_z",
            "hot_fraction",
        ]:
            fit, _ = detect_change(d, feature, config["temporal"], permutations=False)
            rows.append({"ablation": "feature", "facility": unit, **fit})
    joint = (
        observations[observations.facility.isin(["bf1", "bf2"])]
        .groupby("date")
        .agg(usable=("usable", "all"), topk_background_excess=("topk_background_excess", "mean"))
        .reset_index()
    )
    fit, _ = detect_change(
        joint, config["temporal"]["primary_feature"], config["temporal"], permutations=False
    )
    rows.append({"ablation": "aggregate_bfs", "facility": "both_bfs", **fit})
    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        obs = extract(shifted_scenes(scenes, dx, dy), config)
        for unit in ["bf1", "bf2"]:
            fit, _ = detect_change(
                obs[obs.facility == unit],
                config["temporal"]["primary_feature"],
                config["temporal"],
                permutations=False,
            )
            rows.append({"ablation": f"registration_{dx}_{dy}_pixels", "facility": unit, **fit})
    for setting in ["cloud_fraction", "clear_fraction"]:
        good = (
            observations.cloud_fraction <= 0.05
            if setting == "cloud_fraction"
            else observations.clear_fraction >= 0.95
        )
        for unit in ["bf1", "bf2"]:
            fit, _ = detect_change(
                observations[(observations.facility == unit) & good],
                config["temporal"]["primary_feature"],
                config["temporal"],
                permutations=False,
            )
            rows.append({"ablation": "strict_" + setting, "facility": unit, **fit})
    result = pd.DataFrame(rows)
    result.to_csv(config["output_dir"] / "feature_ablation.csv", index=False)
    return result


def documentary_comparison(imagery, config):
    # This function is called only after imagery_only_changes.json was persisted.
    rows = [
        {
            "source_id": "S01",
            "publication_date": "2024-03 (PDF edition created 2024-03-27)",
            "industrial_fact_date": "September 2023",
            "fact": "BF1 idled during September; exact day not supplied",
            "reliability": "company-authored annual report; local p.99 verified",
            "comparison": f"Imagery candidate {imagery['bf1'].get('change_date')}; month-level agreement only",
            "role": "post-fit corroboration",
        },
        {
            "source_id": "S02",
            "publication_date": "2023-10-13",
            "industrial_fact_date": "September 2023",
            "fact": "September maintenance idling followed by decision not to restart",
            "reliability": "industry report citing local media",
            "comparison": "October publication/continuation decision is not an October shutdown label",
            "role": "post-fit corroboration",
        },
    ]
    pd.DataFrame(rows).to_csv(config["output_dir"] / "evidence_ledger.csv", index=False)
    return {
        "prior_knowledge_disclosed": True,
        "independence_limit": "Operating history was known to the analyst. The fit has no event-date inputs, but this is not blind out-of-sample validation.",
        "month_agreement": str(imagery["bf1"].get("change_date", "")).startswith("2023-09"),
        "industrial_event_day": "unavailable; do not equate best split day to actual shutdown day",
        "reporting_lag": "September idling is reported/extended in October; corporate filing is retrospective.",
    }


def write_blockers(config):
    blockers = {
        "satellite_inputs": "available: 73 dates, 949 rasters; two empty spectral acquisitions rejected",
        "monthly_production_ground_truth": "unavailable: absolute monthly tonnage accuracy, MAE/MAPE and validation R-squared cannot be estimated",
        "verified_2023_unit_capacities": "incomplete: BF2 order-2 Mt rating has ambiguous output basis; BF1 rating and exact BOF ceiling are not verified",
        "utilization_and_metal_balance": "unavailable: utilization, scrap share and yield are conditional assumptions, not satellite retrievals",
        "coke_and_slag_subasset_geometry": "unresolved: excluded from facility-specific claims",
        "raw_SAFE_quality_and_sun_angle": "not supplied: saturation and thin-cloud/shadow effects cannot be fully diagnosed",
        "multisensor_inputs": "not retrieved or analyzed; VIIRS/Landsat/SAR are proposed followups only",
        "historical_calibration_inputs": "Official catalogue found H1 2023 products; pixel-download probe returned HTTP 401. No H1/multi-year pixel features or matched monthly output labels; M2 not fitted.",
        "online_detection_latency": "not evaluated: retrospective two-sided split uses future observations; acquisition gaps are not decision latency",
    }
    write_json(config["output_dir"] / "blockers.json", blockers)
    return blockers
