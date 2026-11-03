"""Annual-constrained scenario: one common furnace load L chosen so that the whole of 2023 matches
the reported 2.4 Mt (rounded, so 2.35-2.45 Mt), then the July-December total under that load.

This deliberately departs from the project rule "the annual total is never used to fit": it is an
optional, clearly labelled customer band, not the project's central estimate and not a validation.

Fixed (central values, metadata/assumptions.yaml): 4.0 Mt/yr total hot-metal capacity for the two BFs,
94 % yield, 15 % scrap share, ceiling 4.0 Mt/yr x 90 %.
Varied: reported total 2.35-2.45 Mt; BF2 ramp-up 0-30 days after 1 April; BF1 split within the
documented month (1-30 Sep); BF1/BF2 capacity ratio 0.8-1.2 (BF1 rating unverified); BF1 residual 0-3 %.
Known history: BF1 alone Jan-Mar (BF2 idle since Dec 2022), BF2 back in April, BF1 idled in September.
"""

import itertools
import json
from datetime import date, timedelta
from pathlib import Path

TOTAL_CAP = 4.0  # Mt/yr hot metal, both BFs
FACTOR = 0.94 / (1 - 0.15)  # crude steel per tonne of hot metal
CEILING = 4.0 * 0.90  # Mt/yr crude steel


def year_2023(load, ramp_days, split, ratio, residual):
    cap_bf1 = TOTAL_CAP * ratio / (1 + ratio)
    cap_bf2 = TOTAL_CAP / (1 + ratio)
    total = h2 = 0.0
    day = date(2023, 1, 1)
    while day.year == 2023:
        bf2_on = (day - date(2023, 4, 1)).days >= ramp_days  # BF2 back from 1 April plus ramp-up
        hot_metal = cap_bf1 * (residual if day >= split else load) + (cap_bf2 * load if bf2_on else 0.0)
        rate = min(hot_metal * FACTOR, CEILING) / 365.0
        total += rate
        if day >= date(2023, 7, 1):
            h2 += rate
        day += timedelta(days=1)
    return total, h2


def solve_load(target, *args):
    lo, hi = 0.2, 1.5
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if year_2023(mid, *args)[0] < target else (lo, mid)
    return (lo + hi) / 2


rows = []
for target, ramp, split, ratio, residual in itertools.product(
    [2.35, 2.40, 2.45], [0, 30], [date(2023, 9, 1), date(2023, 9, 5), date(2023, 9, 30)],
    [0.8, 1.0, 1.2], [0.0, 0.03],
):
    load = solve_load(target, ramp, split, ratio, residual)
    rows.append({"annual_mt": target, "bf2_ramp_days": ramp, "split": split.isoformat(), "bf1_bf2_ratio": ratio,
                 "bf1_residual": residual, "load": round(load, 3),
                 "h2_mt": round(year_2023(load, ramp, split, ratio, residual)[1], 3)})

h2 = [r["h2_mt"] for r in rows]
loads = [r["load"] for r in rows]
reference = next(r for r in rows if r["annual_mt"] == 2.40 and r["bf2_ramp_days"] == 0 and
                 r["split"] == "2023-09-05" and r["bf1_bf2_ratio"] == 1.0 and r["bf1_residual"] == 0.03)
summary = {"h2_min": min(h2), "h2_max": max(h2), "load_min": min(loads), "load_max": max(loads),
           "h2_reference": reference["h2_mt"], "load_reference": reference["load"], "rows": rows}
out = Path(__file__).resolve().parents[1] / "data" / "annual_constrained.json"
out.write_text(json.dumps(summary, indent=1))
print(json.dumps({k: v for k, v in summary.items() if k != "rows"}, indent=1))
