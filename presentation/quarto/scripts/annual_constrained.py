"""Annual-constrained scenario: one common furnace load L chosen so that the whole of 2023 matches
the reported 2.4 Mt (rounded, so 2.35-2.45 Mt), then the July-December total under that load.

This deliberately departs from the project rule "the annual total is never used to fit": it is an
optional, clearly labelled customer band, not the project's central estimate.

Fixed (central values, metadata/assumptions.yaml): 2.0 Mt/yr hot-metal capacity per BF, 94 % yield,
15 % scrap share, ceiling 4.0 Mt/yr x 90 %, BF1 residual 3 % after the split.
Varied: reported total 2.35-2.45 Mt; BF2 ramp-up 0-30 days after 1 April; split date 13 Aug - 7 Sep.
Known history: BF1 alone Jan-Mar (BF2 idle since Dec 2022), BF2 back in April, BF1 low after the split.
"""

import itertools
import json
from datetime import date
from pathlib import Path

CAP = 2.0  # Mt/yr hot metal per BF
FACTOR = 0.94 / (1 - 0.15)  # crude steel per tonne of hot metal
CEILING = 4.0 * 0.90  # Mt/yr crude steel
RESIDUAL = 0.03


def crude_rate(load_bf1, load_bf2):
    return min(CAP * (load_bf1 + load_bf2) * FACTOR, CEILING) / 365.0


def year_2023(load, ramp_days, split):
    total = h2 = 0.0
    day = date(2023, 1, 1)
    while day.year == 2023:
        bf2_on = (day - date(2023, 4, 1)).days >= ramp_days  # BF2 back from 1 April plus ramp-up
        bf1 = RESIDUAL if day >= split else load
        rate = crude_rate(bf1, load if bf2_on else 0.0)
        total += rate
        if day >= date(2023, 7, 1):
            h2 += rate
        day = date.fromordinal(day.toordinal() + 1)
    return total, h2


def solve_load(target, ramp_days, split):
    lo, hi = 0.2, 1.2
    for _ in range(60):
        mid = (lo + hi) / 2
        if year_2023(mid, ramp_days, split)[0] < target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


rows = []
for target, ramp, split in itertools.product(
    [2.35, 2.40, 2.45], [0, 30], [date(2023, 8, 13), date(2023, 9, 5), date(2023, 9, 7)]
):
    load = solve_load(target, ramp, split)
    rows.append({"annual_mt": target, "bf2_ramp_days": ramp, "split": split.isoformat(),
                 "load": round(load, 3), "h2_mt": round(year_2023(load, ramp, split)[1], 3)})

h2 = [r["h2_mt"] for r in rows]
loads = [r["load"] for r in rows]
summary = {"h2_min": min(h2), "h2_max": max(h2), "load_min": min(loads), "load_max": max(loads),
           "h2_reference": next(r["h2_mt"] for r in rows if r["annual_mt"] == 2.40 and r["bf2_ramp_days"] == 0
                                and r["split"] == "2023-09-05"),
           "rows": rows}
out = Path(__file__).resolve().parents[1] / "data" / "annual_constrained.json"
out.write_text(json.dumps(summary, indent=1))
print(json.dumps({k: v for k, v in summary.items() if k != "rows"}, indent=1))
for r in rows:
    print(r)
