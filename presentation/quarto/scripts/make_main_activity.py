"""Build the two-furnace talk figure from committed public-rerun observations.

The full diagnostic plot remains in the appendix. No point or range is omitted.
"""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402


def main():
    here = Path(__file__).resolve().parents[1]
    observations = pd.read_csv(here / "data/public_rerun_observations.csv", parse_dates=["date"])
    summary = json.loads((here / "data/public_rerun_summary.json").read_text())
    split = pd.Timestamp(summary["changes"]["bf1"]["change_date"])
    usable = observations[observations.usable & observations.facility.isin(["bf1", "bf2"])]
    upper = max(1.15, float(usable.topk_background_excess.max()) + 0.1)
    plt.rcParams.update(
        {
            "font.family": "Arial",
            "font.size": 18,
            "svg.fonttype": "none",
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.spines.left": False,
            "axes.edgecolor": "#B9B2A5",
            "text.color": "#141B2D",
            "axes.labelcolor": "#141B2D",
            "xtick.color": "#5B6372",
            "ytick.color": "#5B6372",
        }
    )
    fig, axes = plt.subplots(2, 1, figsize=(14, 6.2), sharex=True, sharey=True)
    fig.subplots_adjust(left=0.09, right=0.98, top=0.9, bottom=0.12, hspace=0.45)
    for ax, unit, name, color in zip(
        axes, ["bf1", "bf2"], ["Blast furnace 1", "Blast furnace 2"], ["#C2410C", "#2563A6"]
    ):
        frame = usable[usable.facility == unit]
        hot = frame.hot_pixel_count > 0
        ax.scatter(frame.date[hot], frame.topk_background_excess[hot], s=65, color=color, zorder=3)
        ax.scatter(
            frame.date[~hot],
            frame.topk_background_excess[~hot],
            s=55,
            facecolor="none",
            edgecolor=color,
            linewidth=1.5,
            zorder=3,
        )
        ax.axvline(split, color="#5B6372", linestyle="--", linewidth=1.5)
        ax.set_title(name, loc="left", fontsize=20, fontweight="bold", pad=8)
        ax.set_ylim(-0.08, upper)
        ax.grid(axis="y", color="#E4DFD4")
        ax.set_axisbelow(True)
        ax.tick_params(length=0)
        if unit == "bf1":
            event = frame.loc[frame.topk_background_excess.idxmax()]
            ax.annotate(
                "14 Oct: isolated high value",
                xy=(event.date, event.topk_background_excess),
                xytext=(pd.Timestamp("2023-10-25"), 0.75),
                fontsize=15,
                arrowprops={"arrowstyle": "-", "color": "#5B6372"},
            )
    axes[0].text(
        1,
        1.18,
        "Filled: hot pixels present   Open: none",
        transform=axes[0].transAxes,
        ha="right",
        fontsize=15,
    )
    axes[-1].xaxis.set_major_locator(mdates.MonthLocator())
    axes[-1].xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    axes[-1].set_xlim(pd.Timestamp("2023-06-28"), pd.Timestamp("2024-01-02"))
    fig.text(0.015, 0.5, "Background-adjusted B12 − B11", va="center", rotation=90, fontsize=18)
    target = here / "figures/fig_activity_main.svg"
    fig.savefig(target, transparent=True)
    target.write_text("\n".join(line.rstrip() for line in target.read_text().splitlines()) + "\n")
    plt.close(fig)


if __name__ == "__main__":
    main()
