"""Build the presentation figures from the committed project outputs.

Run from anywhere:  python presentation/quarto/scripts/make_figures.py
Inputs : outputs/*.csv, metadata/facilities.geojson
Outputs: presentation/quarto/figures/*.svg
"""

from __future__ import annotations

import csv
import json
import math
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Polygon  # noqa: E402

REPO = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parents[1] / "figures"
OUT.mkdir(exist_ok=True)

PAPER = "#F7F5F0"
INK = "#141B2D"
MUTED = "#5B6372"
GRID = "#E4DFD4"
HEAT = "#C2410C"
COOL = "#2563A6"
HEAT_WASH = "#F4D9CC"
NEUTRAL = "#B9B2A5"

plt.rcParams.update(
    {
        "font.family": ["Inter", "DejaVu Sans"],
        "font.size": 18,
        "font.weight": "normal",
        "svg.fonttype": "none",
        "axes.edgecolor": GRID,
        "axes.labelcolor": MUTED,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "figure.facecolor": "none",
        "axes.facecolor": "none",
    }
)

MONTHS = ["Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def save(fig, name: str) -> None:
    fig.savefig(OUT / name, transparent=True, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)


def style_axis(ax) -> None:
    ax.grid(axis="y", color=GRID, linewidth=1)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)
    ax.spines["bottom"].set_color(NEUTRAL)


def rounded_bar(ax, x, height, width, color):
    """Thin column growing from a single baseline."""
    ax.bar(x, height, width=width, color=color, linewidth=0)


monthly = read_csv(REPO / "outputs" / "monthly_production_estimates.csv")
models = read_csv(REPO / "outputs" / "model_comparison.csv")


# 1. Monthly SWIR activity, BF1 vs BF2 (small multiples, shared axis) -----------------
activity = {"bf1": [], "bf2": []}
for row in monthly:
    obs = json.loads(row["observed_swir_activity"])
    activity["bf1"].append(obs["bf1"])
    activity["bf2"].append(obs["bf2"])

fig, axes = plt.subplots(1, 2, figsize=(12, 4.8), sharey=True)
panels = [
    ("bf1", "Blast furnace 1", "Regime change detected ≈ 5 Sep", HEAT),
    ("bf2", "Blast furnace 2", "No regime change detected", COOL),
]
for ax, (key, title, subtitle, color) in zip(axes, panels):
    ax.set_ylim(0, 0.5)
    ax.set_xlim(-0.6, 5.6)
    style_axis(ax)
    for i, value in enumerate(activity[key]):
        shade = color
        if key == "bf1" and i >= 2:
            shade = "#E3A68A"
        rounded_bar(ax, i, value, 0.46, shade)
        ax.text(i, value + 0.012, f"{value:.3f}", ha="center", va="bottom", fontsize=17, color=INK)
    if key == "bf1":
        ax.axvline(1.5, color=INK, linewidth=1.2, linestyle=(0, (4, 4)))
    ax.set_xticks(range(6), MONTHS)
    ax.set_title(f"{title}\n", loc="left", fontsize=21, color=INK, fontweight="bold", pad=6)
    ax.text(0, 1.04, subtitle, transform=ax.transAxes, fontsize=17, color=MUTED)
axes[0].set_ylabel("SWIR activity proxy (B12 − B11 excess)")
save(fig, "fig_activity.svg")


# 2. Monthly crude-steel scenarios ----------------------------------------------------
cent = [float(r["estimated_steel_tonnes_central"]) / 1e3 for r in monthly]
low = [float(r["estimated_steel_tonnes_low"]) / 1e3 for r in monthly]
high = [float(r["estimated_steel_tonnes_high"]) / 1e3 for r in monthly]

fig, ax = plt.subplots(figsize=(9.5, 5.6))
ax.set_ylim(0, 420)
ax.set_xlim(-0.6, 5.6)
style_axis(ax)
for i in range(6):
    ax.add_patch(
        FancyBboxPatch(
            (i - 0.17, low[i]), 0.34, high[i] - low[i],
            boxstyle="round,pad=0,rounding_size=0.12", mutation_aspect=420 / 6 * 0.9,
            linewidth=0, facecolor=HEAT_WASH,
        )
    )
    ax.plot([i - 0.26, i + 0.26], [cent[i], cent[i]], color=HEAT, linewidth=5, solid_capstyle="round")
    ax.text(i, cent[i] + 9, f"{cent[i]:.0f}", ha="center", va="bottom", fontsize=19, color=INK, fontweight="bold")
ax.axvline(1.5, color=INK, linewidth=1.2, linestyle=(0, (4, 4)))
ax.text(1.56, 412, "BF1 split ≈ 5 Sep", fontsize=17, color=INK, va="top")
ax.set_xticks(range(6), MONTHS)
ax.set_ylabel("Crude steel (kt per month)")
ax.plot([], [], color=HEAT, linewidth=5, label="Central scenario (M1_split)")
ax.add_patch(plt.Rectangle((0, 0), 0, 0, facecolor=HEAT_WASH, label="Conditional low–high envelope"))
ax.legend(loc="lower left", frameon=False, fontsize=17, ncols=1, bbox_to_anchor=(0, -0.36))
save(fig, "fig_monthly.svg")


# 3. Six-month totals by model ----------------------------------------------------------
totals = defaultdict(float)
for row in models:
    totals[(row["model"], row["scenario"])] += float(row["crude_steel_tonnes"]) / 1e6
rows = [
    ("M1_split", "primary · BF1 split → lower load", HEAT),
    ("M1", "diagnostic · heat = operation", COOL),
    ("M0", "baseline · no satellite input", NEUTRAL),
]
fig, ax = plt.subplots(figsize=(9.5, 5.2))
ax.set_xlim(0, 2.6)
ax.set_ylim(-0.6, 2.6)
ax.grid(axis="x", color=GRID, linewidth=1)
ax.set_axisbelow(True)
ax.tick_params(length=0)
ax.spines["bottom"].set_visible(False)
for j, (key, label, color) in enumerate(rows):
    y = 2 - j
    lo, ce, hi = totals[(key, "low")], totals[(key, "central")], totals[(key, "high")]
    ax.plot([lo, hi], [y, y], color=color, linewidth=6, solid_capstyle="round", alpha=0.35)
    ax.scatter([ce], [y], s=260, color=color, edgecolor=PAPER, linewidth=3, zorder=3)
    ax.text(ce, y + 0.32, f"{ce:.2f} Mt", ha="center", fontsize=19, color=INK, fontweight="bold")
ax.set_yticks([2, 1, 0], [f"{k}\n{lab}" for k, lab, _ in rows], fontsize=17, color=INK)
ax.set_ylim(-0.5, 2.7)
ax.set_xlabel("Crude steel, July–December 2023 (Mt)")
save(fig, "fig_models.svg")


# 4. Usable dates per month --------------------------------------------------------------
dates = [int(r["valid_scenes"]) for r in monthly]
fig, ax = plt.subplots(figsize=(7.5, 4.6))
ax.set_ylim(0, 15)
ax.set_xlim(-0.6, 5.6)
style_axis(ax)
for i, value in enumerate(dates):
    rounded_bar(ax, i, value, 0.5, COOL)
    ax.text(i, value + 0.3, str(value), ha="center", va="bottom", fontsize=19, color=INK, fontweight="bold")
ax.set_xticks(range(6), MONTHS)
ax.set_yticks([0, 5, 10, 15])
ax.set_ylabel("Dates usable for both BFs")
save(fig, "fig_coverage.svg")


# 5. Schematic site map from OSM footprints ---------------------------------------------
geo = json.loads((REPO / "metadata" / "facilities.geojson").read_text(encoding="utf-8"))
lon0, lat0 = 4.887, 43.437
kx = 111_320 * math.cos(math.radians(lat0))
ky = 110_540


def to_m(coords):
    return [((lon - lon0) * kx, (lat - lat0) * ky) for lon, lat in coords]


style = {
    "bf1": (HEAT, "BF1"),
    "bf2": (HEAT, "BF2"),
    "steelshop": ("#8C8579", "Steelshop (BOF)"),
    "sinter": ("#8C8579", "Sinter plant"),
    "control_west": (COOL, "Control W"),
    "control_east": (COOL, "Control E"),
}
fig, ax = plt.subplots(figsize=(7.5, 4.8))
for feat in geo["features"]:
    key = feat["properties"]["facility"]
    color, label = style[key]
    pts = to_m(feat["geometry"]["coordinates"][0])
    control = key.startswith("control")
    ax.add_patch(
        Polygon(
            pts, closed=True, facecolor="none" if control else color,
            edgecolor=color, linewidth=2.5 if control else 0, linestyle=(0, (3, 2)) if control else "-",
            alpha=1 if control else 0.9,
        )
    )
    if key.startswith("bf"):
        cx = sum(p[0] for p in pts) / len(pts)
        cy = sum(p[1] for p in pts) / len(pts)
        ax.add_patch(plt.Circle((cx, cy), 80, facecolor="none", edgecolor=HEAT, linewidth=1.2, linestyle=(0, (2, 2))))
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    ax.text(max(xs) + 110 if key.startswith("bf") else max(xs) + 60, (min(ys) + max(ys)) / 2, label, fontsize=18, color=INK, va="center", fontweight="bold")
centres = {}
for feat in geo["features"]:
    pts = to_m(feat["geometry"]["coordinates"][0])
    centres[feat["properties"]["facility"]] = (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))
(x1, y1), (x2, y2) = centres["bf1"], centres["bf2"]
ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops={"arrowstyle": "<->", "color": INK, "lw": 1.2})
ax.text((x1 + x2) / 2 - 60, (y1 + y2) / 2, "249 m", ha="right", va="center", fontsize=16, color=INK)
ax.plot([-1500, -1000], [-850, -850], color=INK, linewidth=3)
ax.text(-1250, -800, "500 m", ha="center", fontsize=16, color=INK)
ax.set_aspect("equal")
ax.set_xlim(-1650, 2050)
ax.set_ylim(-950, 1200)
ax.axis("off")
save(fig, "fig_site.svg")

print("figures written to", OUT)
