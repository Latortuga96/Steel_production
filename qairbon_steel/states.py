"""Unlabelled optical evidence scores and an intentionally simple two-state HMM.

Probabilities describe a high-anomaly optical state under assumed emissions.
They are not calibrated probabilities of furnace operation. There are no event
dates, capacities or output labels in this module. Unknown views stay unknown.
"""

import numpy as np
import pandas as pd
from scipy.special import expit, logsumexp
from scipy.stats import norm


def smooth_two_state(score, dates, duration_days=14.0):
    """Fixed N(0,1)/N(3,1) score emissions and symmetric continuous-time switches.

    Starting state prior is 0.5/0.5; exponential dwell mean is duration_days.
    Irregular time gaps reduce persistence. This is retrospective smoothing.
    """
    score = np.asarray(score, dtype=float)
    if not len(score):
        return np.array([])
    if duration_days <= 0 or not np.isfinite(score).all():
        raise ValueError("Finite scores and positive dwell time are required")
    times = pd.DatetimeIndex(pd.to_datetime(dates))
    if not times.is_monotonic_increasing or times.has_duplicates:
        raise ValueError("State dates must be unique and ordered")
    emissions = np.column_stack([norm.logpdf(score, 0, 1), norm.logpdf(score, 3, 1)])
    transitions = []
    for gap in (times[1:] - times[:-1]).total_seconds() / 86400:
        stay = 0.5 + 0.5 * np.exp(-2 * gap / duration_days)
        transitions.append(np.log(np.maximum([[stay, 1 - stay], [1 - stay, stay]], 1e-300)))
    forward = np.empty_like(emissions)
    backward = np.zeros_like(emissions)
    forward[0] = np.log(0.5) + emissions[0]
    for t in range(1, len(score)):
        forward[t] = emissions[t] + logsumexp(forward[t - 1][:, None] + transitions[t - 1], axis=0)
    for t in range(len(score) - 2, -1, -1):
        backward[t] = logsumexp(
            transitions[t] + emissions[t + 1][None, :] + backward[t + 1][None, :], axis=1
        )
    posterior = forward + backward
    return np.exp(posterior[:, 1] - logsumexp(posterior, axis=1))


def infer_states(observations, settings):
    rows = []
    for unit, d in observations.groupby("facility", sort=False):
        d = d.sort_values("date").copy()
        valid = d.usable & d.robust_background_z.notna()
        # Winsorization limits a single extreme pixel's influence on the HMM.
        score = d.loc[valid, "robust_background_z"].clip(-3, 6).to_numpy()
        baseline = expit(3 * score - 4.5)  # N(0,1) vs N(3,1), equal class priors.
        alternatives = [
            smooth_two_state(score, d.loc[valid, "date"], duration)
            for duration in settings["dwell_sensitivity_days"]
        ]
        central = smooth_two_state(score, d.loc[valid, "date"], settings["dwell_days"])
        d["baseline_high_anomaly_probability"] = np.nan
        d["high_anomaly_probability"] = np.nan
        d["probability_sensitivity_low"] = np.nan
        d["probability_sensitivity_high"] = np.nan
        d.loc[valid, "baseline_high_anomaly_probability"] = baseline
        d.loc[valid, "high_anomaly_probability"] = central
        if len(score):
            d.loc[valid, "probability_sensitivity_low"] = np.min(alternatives, axis=0)
            d.loc[valid, "probability_sensitivity_high"] = np.max(alternatives, axis=0)
        d["optical_state"] = "unknown"
        d.loc[valid, "optical_state"] = "ambiguous"
        # Require multiple hot pixels for the transparent high-evidence label.
        strong = valid & (d.robust_background_z >= 3) & (d.hot_pixel_count >= 2)
        weak = valid & (d.robust_background_z <= 1) & (d.hot_pixel_count == 0)
        d.loc[strong, "optical_state"] = "high_anomaly"
        d.loc[weak, "optical_state"] = "low_anomaly"
        d["probability_status"] = "assumed emission likelihood; uncalibrated operation proxy"
        rows.append(
            d[
                [
                    "acquisition",
                    "date",
                    "facility",
                    "optical_state",
                    "robust_background_z",
                    "baseline_high_anomaly_probability",
                    "high_anomaly_probability",
                    "probability_sensitivity_low",
                    "probability_sensitivity_high",
                    "probability_status",
                ]
            ]
        )
    return pd.concat(rows, ignore_index=True)
