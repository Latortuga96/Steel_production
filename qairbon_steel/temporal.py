"""Missingness-aware aggregation and one generic two-sided rank change point.

No industrial event dates enter these functions. Ranks reduce sensitivity to
isolated large SWIR values; block permutation is a diagnostic under an
approximate stationary/exchangeable-block null, not a calibrated outage CI.
"""

import numpy as np
import pandas as pd
from scipy.stats import rankdata


def best_split(values, min_segment):
    values = np.asarray(values, dtype=float)
    n = len(values)
    if n < 2 * min_segment or np.ptp(values) < 1e-12:
        return None
    s0 = float(np.sum((values - values.mean()) ** 2))
    records = []
    for k in range(min_segment, n - min_segment + 1):
        early, late = values[:k], values[k:]
        s1 = float(np.sum((early - early.mean()) ** 2) + np.sum((late - late.mean()) ** 2))
        ll_gain = n * np.log(max(s0, 1e-12) / max(s1, 1e-12))
        records.append((k, s1, ll_gain))
    best = max(records, key=lambda r: r[2])
    return best, records


def detect_change(frame, feature, settings, permutations=True):
    d = frame.loc[frame.usable & frame[feature].notna(), ["date", feature]].sort_values("date")
    y = d[feature].to_numpy(dtype=float)
    n = len(y)
    ranked = rankdata(y, method="average") / max(n, 1)
    fitted = best_split(ranked, settings["min_segment_observations"])
    if fitted is None:
        return {
            "feature": feature,
            "n": n,
            "status": "insufficient_or_constant",
            "change_date": None,
            "bic_improvement": None,
            "block_permutation_p": None,
        }, pd.DataFrame()
    best, records = fitted
    k, sse, ll_gain = best
    dates = pd.to_datetime(d.date).reset_index(drop=True)
    # The event cannot be localized within the acquisition bracket.
    middle = dates[k - 1] + (dates[k] - dates[k - 1]) / 2
    profile = []
    for split, loss, gain in records:
        profile.append(
            {
                "feature": feature,
                "split_after": dates[split - 1].isoformat(),
                "split_before": dates[split].isoformat(),
                "split_index": split,
                "sse": loss,
                "loglik_gain_twice": gain,
                "profile_support": bool(ll_gain - gain <= 2 * settings["support_loglik_loss"]),
            }
        )
    profile = pd.DataFrame(profile)
    support = profile[profile.profile_support]
    bic = ll_gain - 2 * np.log(n)
    p = np.nan
    if permutations and settings["permutation_count"]:
        rng = np.random.default_rng(settings["random_seed"])
        block_size = settings["permutation_block_size"]
        blocks = [ranked[i : i + block_size] for i in range(0, n, block_size)]
        exceed = 0
        for _ in range(settings["permutation_count"]):
            shuffled = np.concatenate([blocks[i] for i in rng.permutation(len(blocks))])
            permutation = best_split(shuffled, settings["min_segment_observations"])
            exceed += permutation[0][2] >= ll_gain - 1e-12
        p = (1 + exceed) / (1 + settings["permutation_count"])
    return {
        "feature": feature,
        "n": n,
        "status": "candidate" if bic > 0 else "no_change_preferred_by_bic",
        "change_date": middle.strftime("%Y-%m-%d"),
        "bracket_start": dates[k - 1].isoformat(),
        "bracket_end": dates[k].isoformat(),
        "support_start": support.split_after.min()[:10],
        "support_end": support.split_before.max()[:10],
        "median_before": float(np.median(y[:k])),
        "median_after": float(np.median(y[k:])),
        "direction": "decrease" if np.median(y[k:]) < np.median(y[:k]) else "increase",
        "bic_improvement": float(bic),
        "block_permutation_p": float(p),
        "note": "Exploratory rank-mean split, unadjusted across facilities/features; no event-date input.",
    }, profile


def monthly_activity(observations, config):
    months = pd.date_range(
        config["start"], config["end_exclusive"], freq="MS", inclusive="left"
    ).strftime("%Y-%m")
    rows = []
    for unit in observations.facility.unique():
        for month in months:
            d = observations[
                (observations.facility == unit) & observations.date.str.startswith(month)
            ]
            valid = d[d.usable]
            row = {
                "month": month,
                "facility": unit,
                "acquisition_count": len(d),
                "usable_count": len(valid),
                "usable_percentage": 100 * len(valid) / len(d) if len(d) else 0.0,
                "clear_pixel_coverage_fraction": float(
                    d.clear_pixel_count.sum() / d.roi_pixel_count.sum()
                )
                if len(d)
                else 0.0,
                "hot_detection_count": int(valid.hot_detected.sum()),
                "hot_detection_fraction": float(valid.hot_detected.mean())
                if len(valid)
                else np.nan,
                "status": "observed_proxy" if len(valid) else "missing_no_interpolation",
            }
            for feature in [
                "b12_q95",
                "b11_q95",
                "topk_swir_difference",
                "background_swir_difference",
                "topk_background_excess",
                "hot_fraction",
            ]:
                row[feature + "_median"] = (
                    float(valid[feature].median()) if valid[feature].notna().any() else np.nan
                )
            rows.append(row)
    return pd.DataFrame(rows)


def gap_statistics(dates):
    dates = pd.DatetimeIndex(pd.to_datetime(dates)).sort_values()
    gaps = np.asarray((dates[1:] - dates[:-1]).total_seconds(), dtype=float) / 86400
    return {
        "count": len(dates),
        "median_gap_days": float(np.median(gaps)) if len(gaps) else np.nan,
        "p90_gap_days": float(np.quantile(gaps, 0.9)) if len(gaps) else np.nan,
        "max_gap_days": float(gaps.max()) if len(gaps) else np.nan,
    }


def coverage(observations):
    rows = []
    all_dates = observations.drop_duplicates("date").date
    rows.append(
        {"facility": "all_acquisitions", **gap_statistics(all_dates), "usable_percentage": 100.0}
    )
    for unit, d in observations.groupby("facility"):
        rows.append(
            {
                "facility": unit,
                **gap_statistics(d.loc[d.usable, "date"]),
                "usable_percentage": 100 * d.usable.mean(),
            }
        )
    joint = observations[observations.facility.isin(["bf1", "bf2"])].groupby("date").usable.all()
    rows.append(
        {
            "facility": "both_bfs",
            **gap_statistics(joint[joint].index),
            "usable_percentage": 100 * joint.mean(),
        }
    )
    return pd.DataFrame(rows)
