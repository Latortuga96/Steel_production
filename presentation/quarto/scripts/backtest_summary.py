"""Summarise the pre-registered backtest (see presentation/quarto/backtest/PREREGISTRATION.md).

Reads the pipeline outputs of the two windows, applies the pre-registered criteria, writes
presentation/quarto/data/backtest_summary.json and backtest_observations.csv, and draws
figures/fig_backtest.svg.

    python presentation/quarto/scripts/backtest_summary.py --w1 /tmp/s2/bt_w1 --w2 /tmp/s2/bt_w2
"""

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
INK, MUTED, GRID, PAPER = "#141B2D", "#5B6372", "#E4DFD4", "#F7F5F0"
COOL, HEAT, NEUTRAL = "#2563A6", "#C2410C", "#B9B2A5"

WINDOWS = {
    "W1": {"event": "BF2 idled, Dec 2022", "direction": "decrease",
           "accept": ("2022-11-16", "2023-01-15"), "month": ("2022-12-01", "2023-01-01")},
    "W2": {"event": "BF2 restart, Apr 2023", "direction": "increase",
           "accept": ("2023-03-17", "2023-05-15"), "month": ("2023-04-01", "2023-05-01")},
}
OTHERS = ["bf1", "sinter", "control_west", "control_east"]

plt.rcParams.update({"font.family": ["Inter", "DejaVu Sans"], "font.size": 18, "svg.fonttype": "none",
                     "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
                     "axes.edgecolor": GRID, "xtick.color": MUTED, "ytick.color": MUTED,
                     "figure.facecolor": "none", "axes.facecolor": "none"})


def evaluate(name, run_dir):
    spec = WINDOWS[name]
    changes = json.loads((run_dir / "imagery_only_changes.json").read_text())["results"]
    bf2 = changes["bf2"]
    date = pd.Timestamp(bf2["change_date"]) if bf2.get("change_date") else None
    detected = bf2["status"] == "candidate" and bf2["direction"] == spec["direction"]
    dated = date is not None and pd.Timestamp(spec["accept"][0]) <= date <= pd.Timestamp(spec["accept"][1])
    false_alarms = [u for u in OTHERS if changes.get(u, {}).get("status") == "candidate"]
    obs = pd.read_csv(run_dir / "observations.csv", parse_dates=["date"])
    usable = int(obs[(obs.facility == "bf2") & obs.usable].shape[0])
    return {
        "window": name, "event": spec["event"], "expected": spec["direction"],
        "bf2_status": bf2["status"], "bf2_direction": bf2.get("direction"),
        "bf2_change_date": bf2.get("change_date"), "bf2_bracket": [bf2.get("bracket_start"), bf2.get("bracket_end")],
        "bf2_bic_improvement": bf2.get("bic_improvement"), "bf2_block_p": bf2.get("block_permutation_p"),
        "bf2_median_before": bf2.get("median_before"), "bf2_median_after": bf2.get("median_after"),
        "bf2_usable_dates": usable,
        "criterion_detection": bool(detected), "criterion_dating": bool(dated),
        "false_alarms": false_alarms,
        "others": {u: {k: changes.get(u, {}).get(k) for k in ["status", "change_date", "direction",
                                                              "bic_improvement", "block_permutation_p"]}
                   for u in OTHERS},
    }, obs


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--w1", type=Path, required=True)
    parser.add_argument("--w2", type=Path, required=True)
    args = parser.parse_args()
    results, frames = [], []
    for name, run_dir in [("W1", args.w1), ("W2", args.w2)]:
        res, obs = evaluate(name, run_dir)
        results.append(res)
        obs["window"] = name
        frames.append(obs)
    data = HERE / "data"
    (data / "backtest_summary.json").write_text(json.dumps(results, indent=1, default=str))
    obs = pd.concat(frames)
    obs[["date", "window", "facility", "usable", "topk_background_excess", "hot_pixel_count"]].to_csv(
        data / "backtest_observations.csv", index=False)

    fig, axes = plt.subplots(2, 1, figsize=(19, 5.6), sharex=True, gridspec_kw={"hspace": 0.45})
    for ax, (key, title, color) in zip(axes, [("bf2", "Blast furnace 2 (documented events)", COOL),
                                              ("bf1", "Blast furnace 1 (no documented event)", HEAT)]):
        d = obs[(obs.facility == key) & obs.usable]
        hot = d.hot_pixel_count > 0
        ax.scatter(d.date[hot], d.topk_background_excess[hot], s=60, color=color, edgecolor=PAPER, zorder=3)
        ax.scatter(d.date[~hot], d.topk_background_excess[~hot], s=46, facecolor=PAPER, edgecolor=color,
                   linewidth=1.6, zorder=3)
        for name, spec in WINDOWS.items():
            ax.axvspan(pd.Timestamp(spec["month"][0]), pd.Timestamp(spec["month"][1]), color="#F4D9CC",
                       alpha=0.7, linewidth=0)
        ax.axvline(pd.Timestamp("2023-02-15"), color=MUTED, linewidth=1, linestyle=(0, (2, 3)))
        for res in results:
            info = res["others"].get(key) if key != "bf2" else {"status": res["bf2_status"],
                                                                 "change_date": res["bf2_change_date"]}
            if info and info.get("status") == "candidate" and info.get("change_date"):
                ax.axvline(pd.Timestamp(info["change_date"]), color=INK, linewidth=1.6, linestyle=(0, (4, 4)))
        ax.grid(axis="y", color=GRID, linewidth=1)
        ax.tick_params(length=0)
        ax.set_title(title, loc="left", fontsize=19, color=INK, fontweight="bold", pad=6)
        ax.set_ylim(-0.08, max(1.15, float(d.topk_background_excess.max()) + 0.05))
    axes[0].set_title("shaded: documented month · dashed: detected split · dotted: window boundary",
                      loc="right", fontsize=14, color=MUTED, pad=6)
    axes[-1].xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%b %y"))
    fig.text(0.085, 0.5, "SWIR activity proxy", rotation=90, fontsize=16, color=MUTED, va="center")
    fig.savefig(HERE / "figures" / "fig_backtest.svg", transparent=True, bbox_inches="tight", pad_inches=0.05)
    print(json.dumps(results, indent=1, default=str))


if __name__ == "__main__":
    main()
