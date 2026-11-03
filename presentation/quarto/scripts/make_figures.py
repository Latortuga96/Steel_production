"""Build the presentation figures from the committed project outputs.

Run from anywhere:  python presentation/quarto/scripts/make_figures.py
Inputs : outputs/*.csv, metadata/facilities.geojson
Outputs: presentation/quarto/figures/*.svg
"""

from __future__ import annotations

import csv
import numpy as np
import json
import math
from collections import defaultdict
from pathlib import Path

import matplotlib
import matplotlib.dates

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
ax.add_patch(plt.Rectangle((0, 0), 0, 0, facecolor=HEAT_WASH, label="Scenario extremes (low–high)"))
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


# 6. Annual crude steel, Méditerranée reporting unit ------------------------------------
history = read_csv(REPO / "metadata" / "production_history.csv")
fig, ax = plt.subplots(figsize=(7.5, 4.8))
years = [int(r["year"]) for r in history]
values = [float(r["crude_steel_tonnes"]) / 1e6 for r in history]
ax.set_ylim(0, 5.2)
style_axis(ax)
for year, value, row in zip(years, values, history):
    verified = row["verification_status"] == "primary_company_pdf_verified"
    ax.bar(year, value, width=0.5, color=HEAT if year == 2023 else NEUTRAL, linewidth=0)
    inside = value > 3.6
    ax.text(year, value - 0.08 if inside else value + 0.06, f"{value:.1f}", ha="center",
            va="top" if inside else "bottom", fontsize=19, color=PAPER if inside else INK, fontweight="bold")
ax.axhline(4.0, color=INK, linewidth=1.2, linestyle=(0, (4, 4)))
ax.text(2023.3, 4.55, "4.0 Mt/yr reference capacity (2025)", fontsize=15, color=INK, va="bottom", ha="right")
ax.set_xticks(years, [str(y) for y in years])
ax.set_ylabel("Crude steel (Mt per year)")
save(fig, "fig_annual.svg")


# 7. Operating history timeline ------------------------------------------------------------
fig, ax = plt.subplots(figsize=(15, 3.6))
months = [(2022, m) for m in range(10, 13)] + [(2023, m) for m in range(1, 13)] + [(2024, 1)]
x_of = {ym: i for i, ym in enumerate(months)}
ax.set_xlim(-0.2, len(months) - 0.8)
ax.set_ylim(-1.6, 2.2)
ax.axis("off")
ax.add_patch(plt.Rectangle((x_of[(2023, 7)], -0.55), 6, 1.1, facecolor="#E9E4DA", linewidth=0))
ax.text(x_of[(2023, 7)] + 3, 0.0, "Study window: 73 Sentinel-2 dates", ha="center", va="center", fontsize=17,
        color=INK, fontweight="bold")
ax.plot([0, len(months) - 1], [-0.75, -0.75], color=NEUTRAL, linewidth=1.5)
for (y, m), i in x_of.items():
    ax.plot([i, i], [-0.82, -0.68], color=NEUTRAL, linewidth=1.2)
    label = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][m - 1]
    ax.text(i + 0.5, -1.05, label, ha="center", fontsize=15, color=MUTED)
    if m == 1 or i == 0:
        ax.text(i + 0.05, -1.5, str(y), ha="left", fontsize=15, color=INK, fontweight="bold")
events = [
    ((2022, 12), "BF2 idled", COOL, 1.25),
    ((2023, 4), "BF2 restarts", COOL, 1.25),
    ((2023, 9), "BF1 idled", HEAT, 1.25),
]
for ym, text, color, yy in events:
    xc = x_of[ym] + 0.5
    ax.plot([xc, xc], [0.62, yy - 0.15], color=color, linewidth=2)
    ax.scatter([xc], [yy - 0.15], s=110, color=color, edgecolor=PAPER, linewidth=2, zorder=3)
    ax.text(xc, yy + 0.05, text, ha="center", va="bottom", fontsize=18, color=INK, fontweight="bold")
ax.text(x_of[(2023, 9)] + 0.5, 1.95, "month known, day not published", ha="center", fontsize=14, color=MUTED)
save(fig, "fig_timeline.svg")


# 8. Why B12: blackbody radiance at furnace temperatures ------------------------------
h, c, k = 6.626e-34, 2.998e8, 1.381e-23
wl = np.linspace(0.4, 2.6, 400) * 1e-6


def planck(lam, t):
    return 2 * h * c**2 / lam**5 / (np.exp(h * c / (lam * k * t)) - 1)


fig, ax = plt.subplots(figsize=(7.6, 5.0))
ax.axvspan(1.565, 1.655, color="#E3ECF6", linewidth=0)
ax.axvspan(2.100, 2.280, color=HEAT_WASH, linewidth=0)
ax.text(1.61, 3e5, "B11", ha="center", fontsize=17, color="#1D4F86", fontweight="bold")
ax.text(2.19, 3e5, "B12", ha="center", fontsize=17, color="#9A3412", fontweight="bold")
wl_um = np.linspace(1.0, 2.6, 300)
for t_c, color in [(1500, "#8F2A06"), (1200, HEAT), (900, "#E08A5A"), (600, NEUTRAL)]:
    rad = planck(wl_um * 1e-6, t_c + 273.15) * 1e-6  # W m-2 sr-1 um-1
    ax.plot(wl_um, rad, color=color, linewidth=3)
    ratio = planck(2.19e-6, t_c + 273.15) / planck(1.61e-6, t_c + 273.15)
    # Sentinel-2A band solar irradiance: B11 245.6, B12 85.3 W m-2 um-1 (ESA). In reflectance units
    # the emitted signal is divided by it, so the reflectance ratio is the radiance ratio x 2.88.
    offset = {1500: 1.8, 1200: 1.15, 900: 0.7}.get(t_c, 1.0)
    ax.text(2.62, rad[-1] * offset, f" {t_c} °C   {ratio:.1f} | {ratio * 245.6 / 85.3:.1f}", va="center",
            fontsize=17, color=INK)
ax.set_yscale("log")
ax.set_xlim(1.0, 2.6)
ax.set_ylim(1e1, 1e6)
ax.text(2.62, 6e5, " B12/B11: radiance | reflectance (S2A)", fontsize=15, color=MUTED)
style_axis(ax)
ax.set_xlabel("Wavelength (µm)")
ax.set_ylabel("Blackbody radiance\n(W m⁻² sr⁻¹ µm⁻¹, log scale)")
save(fig, "fig_planck.svg")


# 9. Monthly central output by model ----------------------------------------------------
series = defaultdict(dict)
for row in models:
    if row["scenario"] == "central":
        series[row["model"]][row["month"]] = float(row["crude_steel_tonnes"]) / 1e3
fig, ax = plt.subplots(figsize=(9.5, 5.4))
ax.set_ylim(0, 320)
ax.set_xlim(-0.3, 5.9)
style_axis(ax)
ax.axvline(1.5, color=INK, linewidth=1.2, linestyle=(0, (4, 4)))
ax.text(1.56, 312, "BF1 split ≈ 5 Sep", fontsize=16, color=INK, va="top")
for key, color, label in [("M1", MUTED, "M1 · optical state read as operation"), ("M0", NEUTRAL, "M0 · no satellite"),
                          ("M1_split", HEAT, "M1_split · primary")]:
    ys = [series[key][m] for m in sorted(series[key])]
    ax.plot(range(6), ys, color=color, linewidth=3.5 if key == "M1_split" else 2.5, marker="o", markersize=9,
            markeredgecolor=PAPER, markeredgewidth=2)
    ax.text(5.12, ys[-1] + (8 if key == "M1" else -8 if key == "M0" else 0), label, va="center",
            fontsize=16, color=INK, fontweight="bold" if key == "M1_split" else "normal")
ax.set_xticks(range(6), MONTHS)
ax.set_ylabel("Crude steel, central (kt per month)")
save(fig, "fig_models_monthly.svg")


# 10. Acquisition calendar (public archive metadata) -----------------------------------
acq = read_csv(Path(__file__).resolve().parents[1] / "data" / "acquisitions.csv")
import datetime as _dt  # noqa: E402

fig, ax = plt.subplots(figsize=(15, 2.9))
start = _dt.date(2023, 7, 1)
for r in acq:
    d = _dt.date.fromisoformat(r["date"])
    cloud = float(r["scene_cloud_cover_pct"])
    x = (d - start).days
    color = COOL if cloud < 10 else ("#9DB8D9" if cloud < 50 else "#D3CEC4")
    ax.bar(x, 1, width=1.6, color=color, linewidth=0)
for i, name in enumerate(["Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]):
    x0 = (_dt.date(2023, 7 + i, 1) - start).days
    ax.axvline(x0 - 0.9, color="#C9C2B5", linewidth=1)
    ax.text(x0 + 14, -0.32, name, ha="center", fontsize=17, color=MUTED)
ax.set_xlim(-2, 185)
ax.set_ylim(-0.5, 1.05)
ax.axis("off")
save(fig, "fig_acquisitions.svg")


# 11. Scene-by-scene activity from the rerun on public Sentinel-2 data ------------------
import pandas as pd  # noqa: E402

DATA = Path(__file__).resolve().parents[1] / "data"
obs = pd.read_csv(DATA / "public_rerun_observations.csv", parse_dates=["date"])
summary = json.loads((DATA / "public_rerun_summary.json").read_text(encoding="utf-8"))
split = pd.Timestamp(summary["changes"]["bf1"]["change_date"])

fig, axes = plt.subplots(4, 1, figsize=(17, 7.8), sharex=True,
                         gridspec_kw={"height_ratios": [1.3, 1.3, 0.75, 0.75], "hspace": 0.34})
panels = [
    ("bf1", "Blast furnace 1", HEAT),
    ("bf2", "Blast furnace 2", COOL),
]
for ax, (key, title, color) in zip(axes[:2], panels):
    d = obs[(obs.facility == key) & obs.usable]
    style_axis(ax)
    ax.axvspan(pd.Timestamp("2023-09-01"), pd.Timestamp("2023-10-01"), color=HEAT_WASH, alpha=0.55, linewidth=0)
    hot = d.hot_pixel_count > 0
    ax.scatter(d.date[hot], d.topk_background_excess[hot], s=60, color=color, edgecolor=PAPER, linewidth=1.2,
               zorder=3)
    ax.scatter(d.date[~hot], d.topk_background_excess[~hot], s=46, facecolor=PAPER, edgecolor=color,
               linewidth=1.6, zorder=3)
    ax.set_ylim(-0.08, 1.15)
    ax.set_title(title, loc="left", fontsize=19, color=INK, fontweight="bold", pad=6)
    if key == "bf1":
        ax.set_title("filled: hot pixels in zone  ·  hollow: none", loc="right", fontsize=14, color=MUTED, pad=6)
    if key == "bf1":
        c = summary["changes"]["bf1"]
        ax.plot([pd.Timestamp("2023-07-01"), split], [c["median_before"]] * 2, color=INK, linewidth=2)
        ax.plot([split, pd.Timestamp("2023-12-31")], [c["median_after"]] * 2, color=INK, linewidth=2)
        ax.text(pd.Timestamp("2023-08-12"), 0.24, f"median {c['median_before']:.3f}",
                fontsize=15, color=INK)
        ax.text(pd.Timestamp("2023-12-02"), 0.22, f"median {c['median_after']:.3f}",
                fontsize=15, color=INK)
        ax.text(pd.Timestamp("2023-10-03"), 0.50, "◀ documented idling (month only)", fontsize=14,
                color="#9A3412", va="top")
        ax.annotate("14 Oct: 6 hot pixels\n(56 % cloudy scene, possible saturation)", xy=(pd.Timestamp("2023-10-14"), 1.044),
                    xytext=(pd.Timestamp("2023-11-20"), 0.80), fontsize=14, color=INK,
                    arrowprops={"arrowstyle": "-", "color": INK, "lw": 1})
for ax in axes[:3]:
    ax.axvline(split, color=INK, linewidth=1.2, linestyle=(0, (4, 4)))
axes[0].text(split - pd.Timedelta(days=1), 1.10, "imagery-only split, 5 Sep ", fontsize=14, color=INK, va="top", ha="right")

ax = axes[2]
style_axis(ax)
for key, marker in [("control_west", "o"), ("control_east", "s")]:
    d = obs[(obs.facility == key) & obs.usable]
    ax.scatter(d.date, d.topk_background_excess, s=34, color=NEUTRAL, marker=marker, edgecolor=PAPER, linewidth=1)
ax.set_ylim(-0.08, 1.15)
ax.set_title("Vegetated controls (W ●, E ■), same scale", loc="left", fontsize=17, color=INK, fontweight="bold", pad=6)

ax = axes[3]
style_axis(ax)
d = obs[(obs.facility == "bf1") & obs.high_anomaly_probability.notna()]
ax.plot(d.date, d.high_anomaly_probability, color="#5B3A85", linewidth=2)
ax.fill_between(d.date, 0, d.high_anomaly_probability, color="#ECE6F3", alpha=0.9, linewidth=0)
ax.set_ylim(0, 1.05)
ax.set_yticks([0, 0.5, 1])
ax.axvline(split, color=INK, linewidth=1.2, linestyle=(0, (4, 4)))
ax.set_title("BF1 optical model: P(hot) stays ≈ 1 even when no hot pixel is seen (mis-calibrated)", loc="left", fontsize=17, color=INK,
             fontweight="bold", pad=6)
axes[-1].xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%b"))
axes[-1].set_xlim(pd.Timestamp("2023-06-28"), pd.Timestamp("2024-01-02"))
fig.text(0.085, 0.62, "SWIR activity proxy (B12 − B11 excess)", rotation=90, fontsize=16, color=MUTED, va="center")
save(fig, "fig_timeseries.svg")


# 12. Plausibility: implied first half vs scenario second half --------------------------
fig, ax = plt.subplots(figsize=(14, 2.9))
h2_low, h2_c, h2_high = 0.5594, 1.1576, 2.3189
ax.barh([0], [2.4 - h2_c], left=[0], height=0.5, color="#D3CEC4", linewidth=0)
ax.barh([0], [h2_c], left=[2.4 - h2_c], height=0.5, color=HEAT, linewidth=0)
ax.text((2.4 - h2_c) / 2, 0, "Jan–Jun implied ≈ 1.24 Mt", ha="center", va="center", fontsize=18, color=INK)
ax.text(2.4 - h2_c / 2, 0, "Jul–Dec central 1.16 Mt", ha="center", va="center", fontsize=18, color="white",
        fontweight="bold")
ax.plot([2.4 - h2_high, 2.4 - h2_low], [-0.45, -0.45], color=INK, linewidth=2.5)
for x in [2.4 - h2_high, 2.4 - h2_low]:
    ax.plot([x, x], [-0.52, -0.38], color=INK, linewidth=2.5)
ax.text(2.4 - h2_high, -0.62, "where the Jan–Jun / Jul–Dec boundary would fall under the low and high scenarios", va="top",
        fontsize=15, color=MUTED)
ax.axvline(2.4, color=INK, linewidth=1.5)
ax.text(2.4, 0.42, "2.4 Mt reported, 2023", ha="right", va="bottom", fontsize=16, color=INK, fontweight="bold")
ax.set_xlim(0, 2.75)
ax.set_ylim(-0.95, 0.75)
ax.set_yticks([])
ax.tick_params(length=0)
ax.spines["bottom"].set_color(NEUTRAL)
ax.set_xlabel("Crude steel, 2023 (Mt)")
save(fig, "fig_plausibility.svg")


# 13. How sure is 1.16 Mt? Ranges from widest to narrowest ------------------------------
ac = json.loads((DATA / "annual_constrained.json").read_text(encoding="utf-8"))
bands = [
    ("Scenario extremes (lowest / highest per month)", 0.559, 2.319, NEUTRAL),
    ("Split date, all features (13 Aug – 11 Nov)", 1.058, 1.450, "#5B3A85"),
    ("Fitted to the 2.4 Mt annual report", ac["h2_min"], ac["h2_max"], HEAT),
]
fig, ax = plt.subplots(figsize=(13, 3.9))
ax.set_xlim(0, 2.5)
ax.set_ylim(-0.6, len(bands) + 0.1)
ax.grid(axis="x", color=GRID, linewidth=1)
ax.set_axisbelow(True)
ax.tick_params(length=0)
for spine in ["left", "bottom"]:
    ax.spines[spine].set_visible(False)
for i, (label, lo, hi, color) in enumerate(bands):
    y = len(bands) - 1 - i
    ax.plot([lo, hi], [y, y], color=color, linewidth=14, solid_capstyle="butt", alpha=0.85)
    ax.text(hi + 0.03, y, f"{lo:.2f}–{hi:.2f} Mt", va="center", fontsize=17, color=INK, fontweight="bold")
ax.axvline(1.158, color=INK, linewidth=2)
ax.text(1.18, len(bands) - 0.25, "central 1.16 Mt", ha="left", fontsize=16, color=INK)
ax.set_yticks(range(len(bands)), [b[0] for b in reversed(bands)], fontsize=17, color=INK)
ax.set_xlabel("Crude steel, July–December 2023 (Mt)")
save(fig, "fig_bands.svg")
