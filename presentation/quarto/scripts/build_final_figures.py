"""Generate the final deck's figures and numerical audit from frozen project data.

python presentation/quarto/scripts/build_final_figures.py --data data
Existing scientific figures are never overwritten. Outputs use figures/final/.
"""

import argparse
import hashlib
import json
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.dates as mdates  # noqa: E402
import matplotlib.font_manager as fm  # noqa: E402
import matplotlib.patheffects as pe  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import rasterio  # noqa: E402
import yaml  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402
from rasterio.features import geometry_mask  # noqa: E402
from rasterio.warp import Resampling, calculate_default_transform, reproject, transform_geom  # noqa: E402
from shapely.geometry import mapping, shape  # noqa: E402

from qairbon_steel.common import load_config  # noqa: E402
from qairbon_steel.preprocess import align, load_facilities, masks_for_grid, pixel_quality  # noqa: E402
from qairbon_steel.scenario_analysis import daily_contributions, one_at_a_time  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
DATA = HERE / "data/final"
FIG = HERE / "figures/final"
PREVIEW = HERE / "review/plots"
INK, MUTED, GRID, PAPER = "#141B2D", "#5B6372", "#DDD8CE", "#F7F5F0"
BF1, BF2, TIMING = "#C2410C", "#2563A6", "#7755A6"
MONTHS = ["Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
HALO = [pe.withStroke(linewidth=3, foreground="#14213D")]
GENERATED = []


def configure():
    FIG.mkdir(parents=True, exist_ok=True)
    PREVIEW.mkdir(parents=True, exist_ok=True)
    for file in (HERE / "fonts").glob("Inter-*.ttf"):
        fm.fontManager.addfont(str(file))
    plt.rcParams.update(
        {
            "font.family": "Inter",
            "font.size": 19,
            # Outlines avoid browser fallback to Times inside external SVG images.
            # The editable chart definitions remain in this Python source.
            "svg.fonttype": "path",
            "svg.hashsalt": "qairbon-final-scientific-deck",
            "text.color": INK,
            "axes.labelcolor": INK,
            "axes.edgecolor": GRID,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.spines.left": False,
            "xtick.color": MUTED,
            "ytick.color": MUTED,
            "figure.facecolor": "none",
            "axes.facecolor": "none",
        }
    )


def save(fig, name):
    svg = FIG / f"{name}.svg"
    fig.savefig(
        svg, bbox_inches="tight", pad_inches=0.12, transparent=True, metadata={"Date": None}
    )
    svg.write_text(
        "\n".join(line.rstrip() for line in svg.read_text(encoding="utf-8").splitlines()) + "\n",
        encoding="utf-8",
    )
    fig.savefig(
        PREVIEW / f"{name}.png",
        bbox_inches="tight",
        pad_inches=0.12,
        dpi=160,
        facecolor=PAPER,
        metadata={"Software": "QAIrbon final figure build"},
    )
    GENERATED.append(name)
    plt.close(fig)


def style(ax, axis="y"):
    ax.grid(axis=axis, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0, pad=8)


def time_series(observations, summary):
    split = pd.Timestamp(summary["changes"]["bf1"]["change_date"])
    valid = observations[observations.usable & observations.facility.isin(["bf1", "bf2"])]
    upper = max(1.15, float(valid.topk_background_excess.max()) + 0.08)
    fig, axes = plt.subplots(2, 1, figsize=(15.4, 5.3), sharex=True, sharey=True)
    fig.subplots_adjust(left=0.1, right=0.99, bottom=0.1, top=0.83, hspace=0.65)
    medians = {}
    for ax, unit, color in zip(axes, ["bf1", "bf2"], [BF1, BF2]):
        d = valid[valid.facility == unit]
        hot = d.hot_pixel_count > 0
        ax.axvspan(
            pd.Timestamp("2023-09-01"),
            pd.Timestamp("2023-10-01"),
            color="#E9C7B6",
            alpha=0.48,
            linewidth=0,
        )
        ax.scatter(
            d.date[hot],
            d.topk_background_excess[hot],
            s=63,
            color=color,
            edgecolor=PAPER,
            linewidth=0.6,
            zorder=3,
        )
        ax.scatter(
            d.date[~hot],
            d.topk_background_excess[~hot],
            s=49,
            facecolor=PAPER,
            edgecolor=color,
            linewidth=1.5,
            zorder=3,
        )
        ax.axvline(split, color=INK, linewidth=1.2, linestyle=(0, (4, 4)))
        ax.set_title(
            f"{unit.upper()}  ·  {len(d)} usable views",
            loc="left",
            fontsize=21,
            fontweight="semibold",
            color=color,
            pad=8,
        )
        ax.set_ylim(-0.065, upper)
        for early, x in [(True, "2023-07-30"), (False, "2023-11-10")]:
            values = d.loc[
                d.date.lt(split) if early else d.date.ge(split), "topk_background_excess"
            ].dropna()
            med = float(values.median())
            medians[f"{unit}_{'before' if early else 'after'}"] = med
            lo, hi = (
                (pd.Timestamp("2023-07-01"), split)
                if early
                else (split, pd.Timestamp("2024-01-01"))
            )
            ax.plot([lo, hi], [med, med], color=color, linewidth=1.8, alpha=0.75)
            ax.text(
                pd.Timestamp(x),
                med + (0.18 if unit == "bf1" else 0.1),
                f"median {med:.3f}",
                fontsize=17,
                color=color,
                bbox={"facecolor": PAPER, "edgecolor": "none", "alpha": 0.85, "pad": 2},
            )
        style(ax)
        if unit == "bf1":
            event = d.loc[d.topk_background_excess.idxmax()]
            ax.annotate(
                "14 Oct: isolated high value",
                xy=(event.date, event.topk_background_excess),
                xytext=(pd.Timestamp("2023-10-27"), 0.8),
                fontsize=16,
                arrowprops={"arrowstyle": "-", "color": MUTED},
            )
    axes[0].text(
        pd.Timestamp("2023-09-05"), upper + 0.06, "5 Sep candidate", fontsize=16, ha="center"
    )
    fig.legend(
        handles=[
            Line2D(
                [],
                [],
                marker="o",
                color="none",
                markerfacecolor=INK,
                markeredgecolor=INK,
                label="hot pixels present",
            ),
            Line2D(
                [],
                [],
                marker="o",
                color="none",
                markerfacecolor=PAPER,
                markeredgecolor=INK,
                label="none detected",
            ),
            Patch(facecolor="#E9C7B6", alpha=0.6, label="reported idling month"),
        ],
        loc="upper center",
        bbox_to_anchor=(0.55, 1.05),
        ncol=3,
        frameon=False,
        fontsize=16,
        handlelength=1,
        columnspacing=1.5,
    )
    axes[-1].set_xlim(pd.Timestamp("2023-06-28"), pd.Timestamp("2024-01-02"))
    axes[-1].xaxis.set_major_locator(mdates.MonthLocator())
    axes[-1].xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    fig.text(0.005, 0.48, "Background-adjusted B12 − B11", rotation=90, va="center", fontsize=19)
    save(fig, "activity_timeseries")
    return medians


def change_explanation(observations, change):
    """Show the ranked supplied-run BF1 series actually used by the split scan."""
    d = observations[(observations.facility == "bf1") & observations.usable].copy()
    d = d.dropna(subset=[change["feature"]]).sort_values("date")
    assert len(d) == change["n"]
    d["rank"] = d[change["feature"]].rank(method="average") / len(d)
    split = pd.Timestamp(change["change_date"])
    fig, ax = plt.subplots(figsize=(12.5, 5.6))
    fig.subplots_adjust(left=.15, right=.98, bottom=.16, top=.83)
    ax.axvspan(d.date.min(), split, color=BF1, alpha=.06, lw=0)
    ax.axvspan(split, d.date.max(), color=BF2, alpha=.04, lw=0)
    ax.scatter(d.date, d["rank"], s=58, color=BF1, edgecolor=PAPER, linewidth=.8, zorder=3)
    ax.axvline(split, color=TIMING, lw=3.2, linestyle="--", zorder=2)
    for keep, lo, hi in [(d.date < split, d.date.min(), split), (d.date >= split, split, d.date.max())]:
        ax.hlines(d.loc[keep,"rank"].mean(), lo, hi, color=INK, lw=3, zorder=4)
    ax.text(.02, 1.17, "BF1 · supplied images · 57 usable dates", transform=ax.transAxes,
            fontsize=23, weight=600, color=INK)
    ax.annotate("5 Sep candidate", xy=(split, 1.01), xycoords=("data", "axes fraction"),
                xytext=(12, 7), textcoords="offset points", color=TIMING, fontsize=19)
    ax.set_ylabel("Ranked SWIR activity (0–1)\nnot raw proxy", fontsize=20)
    ax.set_ylim(-.03,1.05)
    ax.set_yticks([0,.5,1])
    ax.set_xlim(pd.Timestamp("2023-06-27"),pd.Timestamp("2024-01-02"))
    ax.xaxis.set_major_locator(mdates.MonthLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    ax.tick_params(labelsize=20)
    style(ax)
    ax.text(.01,-.23,"Dots: ranked values · dark lines: before / after mean ranks.",
            transform=ax.transAxes, fontsize=17, color=MUTED)
    save(fig,"bf1_change_scan")


def hot_pixel_comparison(observations, split):
    split = pd.Timestamp(split)
    rows = []
    fig, ax = plt.subplots(figsize=(7.5, 4.6))
    ys, labels = [], []
    for i, (unit, color) in enumerate([("bf1", BF1), ("bf2", BF2)]):
        d = observations[(observations.facility == unit) & observations.usable]
        for j, period in enumerate(["Before", "After"]):
            part = d[d.date.lt(split) if j == 0 else d.date.ge(split)]
            n, hot = len(part), int((part.hot_pixel_count > 0).sum())
            percentage = 100 * hot / n
            rows.append(
                {
                    "run": "public_rerun",
                    "facility": unit,
                    "period": period.lower(),
                    "hot_dates": hot,
                    "usable_dates": n,
                    "percentage": percentage,
                    "selected_split": split.date().isoformat(),
                }
            )
            y = i * 3 + j
            ax.barh(y, percentage, height=0.64, color=color, alpha=0.35 if j == 0 else 0.95)
            ax.text(
                percentage + 2,
                y,
                f"{hot}/{n}  ({percentage:.1f}%)",
                va="center",
                fontsize=18,
                color=color,
            )
            ys.append(y)
            labels.append(f"{unit.upper()}  {period.lower()}")
    ax.set_yticks(ys, labels)
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_xlabel("Usable dates with ≥1 hot pixel (%)", fontsize=17)
    ax.set_xticks([0, 25, 50, 75, 100])
    style(ax, "x")
    save(fig, "hot_pixel_contrast")
    frame = pd.DataFrame(rows)
    frame.to_csv(DATA / "hot_pixel_contrast.csv", index=False)
    assert frame.hot_dates.tolist() == [11, 2, 14, 16]
    assert frame.usable_dates.tolist() == [22, 29, 22, 28]
    return frame


def production(assumptions, change):
    p = {name: float(spec["base"]) for name, spec in assumptions["parameters"].items()}
    daily = daily_contributions(p, change["change_date"])
    daily.to_csv(DATA / "daily_furnace_contributions.csv", index=False)
    cols = [
        "bf1_crude_steel_equivalent_tonnes",
        "bf2_crude_steel_equivalent_tonnes",
        "total_crude_steel_tonnes",
    ]
    monthly = daily.groupby("month")[cols].sum().reset_index()
    monthly.to_csv(DATA / "monthly_furnace_contributions.csv", index=False)
    delivered = pd.read_csv(ROOT / "outputs/monthly_production_estimates.csv")
    np.testing.assert_allclose(
        monthly.total_crude_steel_tonnes,
        delivered.estimated_steel_tonnes_central,
        rtol=1e-12,
        atol=1e-7,
    )
    fig, ax = plt.subplots(figsize=(12.8, 5.2))
    x = np.arange(6)
    first = monthly.bf1_crude_steel_equivalent_tonnes.to_numpy() / 1000
    second = monthly.bf2_crude_steel_equivalent_tonnes.to_numpy() / 1000
    ax.bar(x, first, width=0.62, color=BF1, label="BF1 steel equivalent")
    ax.bar(x, second, bottom=first, width=0.62, color=BF2, label="BF2 steel equivalent")
    for i, (a, b) in enumerate(zip(first, second)):
        ax.text(i, a + b + 7, f"{a + b:.0f}", ha="center", fontweight="semibold", fontsize=22)
        if a > 20:
            ax.text(i, a / 2, f"{a:.0f}", color="white", ha="center", va="center", fontsize=19)
        ax.text(i, a + b / 2, f"{b:.0f}", color="white", ha="center", va="center", fontsize=19)
    september = daily[daily.month == "2023-09"]
    before_days = int((pd.to_datetime(september.date) < pd.Timestamp(change["change_date"])).sum())
    after_days = len(september) - before_days
    ax.annotate(f"September: {before_days} days before\n+ {after_days} days after",
                xy=(2.25, first[2] + second[2] + 3), xytext=(2.55, 288),
                fontsize=18, color=INK, ha="left",
                arrowprops={"arrowstyle": "->", "color": MUTED, "lw": 1.4})
    ax.set_xticks(x, MONTHS)
    ax.set_ylim(0, 345)
    ax.set_ylabel("Conditional crude-steel output (kt/month)")
    ax.legend(loc="upper left", bbox_to_anchor=(-0.015, 1.15), ncol=2, frameon=False, fontsize=18)
    style(ax)
    save(fig, "monthly_furnace_contributions")
    return daily, monthly


def tornado(assumptions, change):
    frame = one_at_a_time(
        assumptions, change["change_date"], (change["support_start"], change["support_end"])
    )
    frame.to_csv(DATA / "one_at_a_time_sensitivity.csv", index=False)
    names = {
        "bf1_hot_metal_capacity_tpy": "BF1 nominal capacity",
        "bf2_hot_metal_capacity_tpy": "BF2 nominal capacity",
        "bf1_utilization_before": "BF1 active load",
        "bf1_utilization_after": "BF1 residual load",
        "bf2_utilization": "BF2 load",
        "metallic_to_crude_yield": "Metallic yield",
        "scrap_fraction_of_metallic_charge": "Scrap share",
        "steelshop_crude_capacity_tpy": "Site nominal ceiling",
        "steelshop_availability": "Steelshop availability",
        "candidate_split_date": "Candidate date",
    }
    labels = []
    for row in frame.itertuples():
        if row.kind == "satellite_timing":
            bounds = "–".join(
                pd.Timestamp(value).strftime("%d %b").lstrip("0")
                for value in [row.low_input, row.high_input]
            )
        elif "capacity" in row.parameter:
            bounds = f"{float(row.low_input) / 1e6:g}–{float(row.high_input) / 1e6:g} Mt/yr"
        else:
            bounds = f"{float(row.low_input) * 100:g}–{float(row.high_input) * 100:g}%"
        labels.append(f"{names[row.parameter]}  ·  {bounds}")
    fig, ax = plt.subplots(figsize=(13.3, 6.4))
    center = float(frame.central_output_tonnes.iloc[0]) / 1e6
    for y, row in enumerate(frame.itertuples()):
        color = TIMING if row.kind == "satellite_timing" else BF1
        lo, hi = row.minimum_output_tonnes / 1e6, row.maximum_output_tonnes / 1e6
        ax.barh(y, hi - lo, left=lo, color=color, alpha=0.6, height=0.56)
        ax.plot([lo, hi], [y, y], "|", color=color, markersize=14, markeredgewidth=2)
        if y < 3:
            ax.text(lo - 0.008, y, f"{lo:.3f}", ha="right", va="center", fontsize=16, color=INK)
            ax.text(hi + 0.008, y, f"{hi:.3f}", ha="left", va="center", fontsize=16, color=INK)
        if row.span_tonnes == 0:
            ax.plot([lo], [y], "o", color=color, markersize=5)
    ax.axvline(center, color=INK, linewidth=1.5)
    ax.text(center + 0.006, -0.7, f"central {center:.2f} Mt", fontsize=17)
    ax.set_yticks(range(len(frame)), labels, fontsize=17)
    ax.invert_yaxis()
    ax.set_xlim(0.90, 1.36)
    ax.set_xlabel("July–December scenario total (Mt)")
    ax.legend(
        handles=[
            Patch(facecolor=BF1, alpha=0.6, label="Industrial assumptions"),
            Patch(facecolor=TIMING, alpha=0.6, label="Satellite timing"),
        ],
        loc="upper left",
        bbox_to_anchor=(-0.65, 1.17),
        ncol=2,
        frameon=False,
        fontsize=17,
    )
    style(ax, "x")
    save(fig, "sensitivity_tornado")
    return frame


def tornado_main(frame):
    """Five largest frozen OAT spans, retaining production endpoints and central line."""
    selected = frame.head(5).copy()
    assert selected.parameter.tolist() == ["bf2_utilization", "scrap_fraction_of_metallic_charge",
        "bf2_hot_metal_capacity_tpy", "candidate_split_date", "bf1_utilization_before"]
    names = ["BF2 load · 55–90%", "Scrap share · 10–25%", "BF2 capacity · 1.8–2.2 Mt/year",
             "Candidate date · 12 Aug–14 Sep", "BF1 active load · 55–90%"]
    fig, ax = plt.subplots(figsize=(13.3,4.8))
    center = float(selected.central_output_tonnes.iloc[0]) / 1e6
    for y, row in enumerate(selected.itertuples()):
        color = TIMING if row.kind == "satellite_timing" else BF1
        lo, hi = row.minimum_output_tonnes / 1e6, row.maximum_output_tonnes / 1e6
        ax.barh(y,hi-lo,left=lo,color=color,alpha=.62,height=.5)
        ax.plot([lo,hi],[y,y],"|",color=color,markersize=15,markeredgewidth=2)
        ax.text(lo-.008,y,f"{lo:.3f}",ha="right",va="center",fontsize=18)
        ax.text(hi+.008,y,f"{hi:.3f}",ha="left",va="center",fontsize=18)
    ax.axvline(center,color=INK,lw=1.8)
    ax.text(center+.006,-.65,f"central {center:.2f} Mt",fontsize=18)
    ax.set_yticks(range(5),names,fontsize=19)
    ax.invert_yaxis()
    ax.set_xlim(.90,1.36)
    ax.set_xlabel("July–December modeled steel (Mt)",fontsize=19)
    ax.tick_params(labelsize=18)
    style(ax,"x")
    ax.tick_params(axis="y", pad=25)
    save(fig,"sensitivity_top_five")


def qa_timeline(observations, qa):
    rows = []
    for acquisition, d in observations[observations.facility.isin(["bf1", "bf2"])].groupby(
        "acquisition"
    ):
        assert set(d.facility) == {"bf1", "bf2"}
        date = pd.Timestamp(d.date.iloc[0])
        # Acquisition identifiers contain the UTC time (e.g. 20230701T103631).
        # Compare as strings, including pandas' dedicated string dtype.
        q = qa[qa.acquisition.astype(str) == str(acquisition)]
        q = q[q.facility.isin(["bf1", "bf2"])]
        usable = bool(d.usable.all())
        cloud_related = bool((q.cloud_fraction > 0).any() or (q.bright_cloud_fraction > 0).any())
        rows.append(
            {
                "acquisition": str(acquisition),
                "date": date,
                "month": date.strftime("%Y-%m"),
                "bf1_usable": bool(d.loc[d.facility == "bf1", "usable"].iloc[0]),
                "bf2_usable": bool(d.loc[d.facility == "bf2", "usable"].iloc[0]),
                "both_usable": usable,
                "rejection": "usable"
                if usable
                else "cloud-related"
                if cloud_related
                else "other QA / missing pixels",
            }
        )
    frame = pd.DataFrame(rows).sort_values("date")
    frame.to_csv(DATA / "acquisition_qa_timeline.csv", index=False)
    joint = pd.DatetimeIndex(frame.loc[frame.both_usable, "date"])
    gaps = (joint[1:] - joint[:-1]).total_seconds() / 86400
    counts = frame.groupby("month").both_usable.sum().astype(int).tolist()
    assert len(frame) == 73 and frame.both_usable.sum() == 57
    assert counts == [13, 10, 10, 9, 7, 8]
    fig, ax = plt.subplots(figsize=(15.4, 3.3))
    for y, key, color in [
        (3, None, MUTED),
        (2, "bf1_usable", BF1),
        (1, "bf2_usable", BF2),
        (0, "both_usable", INK),
    ]:
        if key is None:
            ax.scatter(
                frame.date, np.full(len(frame), y), marker="|", s=320, color=color, linewidth=1.8
            )
        else:
            ok = frame[key]
            ax.scatter(frame.date[ok], np.full(int(ok.sum()), y), s=72, color=color)
            for reason, marker in [("cloud-related", "x"), ("other QA / missing pixels", "s")]:
                rejected = ~ok & (frame.rejection == reason)
                ax.scatter(
                    frame.date[rejected],
                    np.full(int(rejected.sum()), y),
                    s=68,
                    color="#A59F95",
                    marker=marker,
                    linewidth=1.3,
                )
    i = int(np.argmax(gaps))
    a, b = joint[i], joint[i + 1]
    ax.plot([a, b], [-0.5, -0.5], color=BF1, linewidth=2)
    ax.text(a + (b - a) / 2, -1.02, f"{gaps[i]:.0f} d gap", ha="center", color=BF1, fontsize=16)
    for start, n in zip(pd.date_range("2023-07-01", periods=6, freq="MS"), counts):
        stop = start + pd.offsets.MonthBegin(1)
        ax.axvspan(start, stop, color=GRID if start.month % 2 else PAPER, alpha=0.23, linewidth=0)
        ax.text(
            start + (stop - start) / 2,
            3.75,
            f"{start.strftime('%b')}\n{n} usable",
            ha="center",
            fontsize=17,
        )
    ax.set_yticks([3, 2, 1, 0], ["Acquired", "BF1 QA", "BF2 QA", "Both pass"])
    ax.set_ylim(-1.2, 4.6)
    ax.set_xlim(pd.Timestamp("2023-06-29"), pd.Timestamp("2024-01-02"))
    ax.xaxis.set_major_locator(mdates.MonthLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    ax.legend(
        handles=[
            Line2D(
                [],
                [],
                marker="o",
                color="none",
                markerfacecolor=INK,
                markeredgecolor=INK,
                label="usable",
            ),
            Line2D(
                [],
                [],
                marker="x",
                color="none",
                markeredgecolor="#A59F95",
                label="cloud-related rejection",
            ),
            Line2D(
                [],
                [],
                marker="s",
                color="none",
                markerfacecolor="#A59F95",
                markeredgecolor="#A59F95",
                label="other QA / missing",
            ),
        ],
        loc="upper left",
        bbox_to_anchor=(-0.01, -0.1),
        ncol=3,
        frameon=False,
        fontsize=16,
    )
    ax.tick_params(length=0)
    save(fig, "acquisition_qa_timeline")
    return {
        "acquired": len(frame),
        "joint_usable": int(frame.both_usable.sum()),
        "monthly_counts": counts,
        "median_gap_days": float(np.median(gaps)),
        "p90_gap_days": float(np.quantile(gaps, 0.9)),
        "maximum_gap_days": float(max(gaps)),
        "rejections": frame.rejection.value_counts().to_dict(),
    }


def real_scene(data):
    config = load_config(ROOT / "config.example.yaml")
    folder = data / "20230708T102601"
    facilities = load_facilities(ROOT / "metadata/facilities.geojson")
    with rasterio.open(folder / "B12.tif") as ref:
        bands = {
            band: align(folder / f"{band}.tif", ref, config["preprocess"])
            for band in ["B02", "B03", "B04", "B8A", "B11", "B12"]
        }
        cm = align(folder / "CM.tif", ref, config["preprocess"], categorical=True)
        masks, backgrounds = masks_for_grid(ref, facilities, config["features"])
        scene = SimpleNamespace(
            bands=bands,
            cm=cm,
            transform=ref.transform,
            crs=ref.crs,
            masks=masks,
            backgrounds=backgrounds,
        )
        transform, width, height = calculate_default_transform(
            ref.crs, "EPSG:32631", ref.width, ref.height, *ref.bounds, resolution=20
        )
    return scene, facilities, config, (transform, width, height)


def project_display(array, scene, grid, categorical=False):
    transform, width, height = grid
    target = np.full((height, width), np.nan, dtype="float32")
    reproject(
        np.asarray(array, dtype="float32"),
        target,
        src_transform=scene.transform,
        src_crs=scene.crs,
        src_nodata=np.nan,
        dst_transform=transform,
        dst_crs="EPSG:32631",
        dst_nodata=np.nan,
        resampling=Resampling.nearest if categorical else Resampling.average,
    )
    return target


def scene_images(data):
    scene, facilities, config, grid = real_scene(data)
    t, w, h = grid
    extent = (t.c, t.c + t.a * w, t.f + t.e * h, t.f)
    metric = {
        u: shape(transform_geom("EPSG:4326", "EPSG:32631", f["geometry"]))
        for u, f in facilities.items()
    }

    def composite(bands, scales=None):
        arrays = []
        for i, band in enumerate(bands):
            a = project_display(scene.bands[band], scene, grid)
            if scales:
                a = np.clip(a / scales[i], 0, 1)
            else:
                lo, hi = np.nanpercentile(a, [2, 98])
                a = np.clip((a - lo) / (hi - lo), 0, 1) ** 0.85
            arrays.append(a)
        rgb = np.stack(arrays, axis=-1)
        return np.dstack([np.nan_to_num(rgb), np.isfinite(rgb).all(axis=-1).astype(float)])

    rgb = composite(["B04", "B03", "B02"])
    swir = composite(["B12", "B11", "B8A"], [0.55, 0.45, 0.40])
    fig, axes = plt.subplots(1, 2, figsize=(13.2, 6.2))
    for ax, image, title in zip(axes, [rgb, swir], ["True colour", "SWIR: B12 / B11 / B8A"]):
        ax.imshow(image, extent=extent, interpolation="nearest")
        for unit, color, shift in [("bf1", BF1, -230), ("bf2", BF2, 320)]:
            geom = metric[unit]
            x, y = geom.exterior.xy
            ax.plot(x, y, color=color, linewidth=2.3)
            cx, cy = geom.centroid.x, geom.centroid.y
            ax.annotate(
                unit.upper(),
                xy=(cx, cy),
                xytext=(cx + 570, cy + shift),
                color="white",
                fontsize=23,
                fontweight="semibold",
                path_effects=HALO,
                arrowprops={"arrowstyle": "-", "color": color, "linewidth": 2},
            )
        ax.set_title(title, loc="left", fontsize=22, fontweight="semibold", pad=12)
        ax.axis("off")
        sx, sy = extent[0] + 200, extent[2] + 220
        ax.plot([sx, sx + 1000], [sy, sy], color=INK, linewidth=3)
        ax.text(
            sx + 500, sy + 100, "1 km", ha="center", color="white", fontsize=18, path_effects=HALO
        )
    fig.subplots_adjust(wspace=0.03)
    save(fig, "site_truecolour_swir")

    qa = pixel_quality(scene, config["preprocess"])
    fig, axes = plt.subplots(1, 2, figsize=(12.8, 5.7))
    counts = {}
    for ax, unit in zip(axes, ["bf1", "bf2"]):
        roi, ring = scene.masks[unit], scene.backgrounds[unit]
        good = roi & qa["clear"]
        eligible = ring & qa["clear"] & ~qa["water"]
        geom = metric[unit]
        candidate = geom.buffer(180).difference(geom.buffer(80))
        candidate_mask = geometry_mask(
            [transform_geom("EPSG:32631", scene.crs, mapping(candidate))],
            roi.shape,
            scene.transform,
            invert=True,
        )
        excluded = candidate_mask & ~eligible & ~roi
        overlay = np.zeros((h, w, 4))
        overlay[project_display(excluded, scene, grid, True) > 0.5] = [0.4, 0.4, 0.4, 0.65]
        overlay[project_display(eligible, scene, grid, True) > 0.5] = [0.25, 0.6, 0.95, 0.7]
        overlay[project_display(good, scene, grid, True) > 0.5] = [0.94, 0.43, 0.15, 0.75]
        overlay[project_display(roi & ~qa["clear"], scene, grid, True) > 0.5] = [0.7, 0.2, 0.7, 0.9]
        ax.imshow(swir, extent=extent, interpolation="nearest")
        ax.imshow(overlay, extent=extent, interpolation="nearest")
        x, y = geom.exterior.xy
        ax.plot(x, y, color="white", linewidth=1.7)
        cx, cy = geom.centroid.x, geom.centroid.y
        ax.set_xlim(cx - 340, cx + 340)
        ax.set_ylim(cy - 340, cy + 340)
        ax.set_title(
            f"{unit.upper()}  ·  {good.sum()}/{roi.sum()} target pixels clear",
            loc="left",
            fontsize=20,
            fontweight="semibold",
            pad=10,
        )
        ax.plot([cx - 300, cx - 100], [cy - 300, cy - 300], color="white", linewidth=3)
        ax.text(
            cx - 200, cy - 275, "200 m", color="white", ha="center", fontsize=17, path_effects=HALO
        )
        ax.axis("off")
        counts[unit] = {
            "target_pixels": int(roi.sum()),
            "clear_target_pixels": int(good.sum()),
            "usable_background_pixels": int(eligible.sum()),
            "clear_fraction": float(good.sum() / roi.sum()),
        }
    fig.legend(
        handles=[
            Patch(facecolor=BF1, label="40 m target buffer"),
            Patch(facecolor=BF2, label="80–180 m background"),
            Patch(facecolor="#666666", label="excluded: buildings / water / QA"),
            Patch(facecolor="white", edgecolor=INK, label="OSM footprint"),
        ],
        loc="lower center",
        bbox_to_anchor=(0.5, -0.055),
        ncol=2,
        frameon=False,
        fontsize=16,
    )
    fig.subplots_adjust(wspace=0.03, bottom=0.1)
    save(fig, "spatial_extraction")
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=ROOT / "data")
    args = parser.parse_args()
    configure()
    project = pd.read_csv(DATA / "project_observations.csv", parse_dates=["date"])
    qa = pd.read_csv(DATA / "project_scene_qa.csv")
    public = pd.read_csv(HERE / "data/public_rerun_observations.csv", parse_dates=["date"])
    public_summary = json.loads((HERE / "data/public_rerun_summary.json").read_text())
    changes = json.loads((DATA / "project_imagery_only_changes.json").read_text())["results"]
    assumptions = yaml.safe_load((ROOT / "metadata/assumptions.yaml").read_text())
    change_explanation(project, changes["bf1"])
    medians = time_series(public, public_summary)
    contrast = hot_pixel_comparison(public, public_summary["changes"]["bf1"]["change_date"])
    daily, monthly = production(assumptions, changes["bf1"])
    sensitivity = tornado(assumptions, changes["bf1"])
    tornado_main(sensitivity)
    coverage = qa_timeline(project, qa)
    masks = scene_images(args.data)
    tests = json.loads((ROOT / "outputs/test_summary.json").read_text())
    audit = {
        "central_h2_tonnes": float(monthly.total_crude_steel_tonnes.sum()),
        "bf1_h2_steel_equivalent_tonnes": float(monthly.bf1_crude_steel_equivalent_tonnes.sum()),
        "bf2_h2_steel_equivalent_tonnes": float(monthly.bf2_crude_steel_equivalent_tonnes.sum()),
        "monthly_central_tonnes": monthly.total_crude_steel_tonnes.tolist(),
        "daily_count": len(daily),
        "daily_ceiling_binding_days": int((daily.ceiling_allocation_factor < 1 - 1e-12).sum()),
        "daily_to_monthly_and_existing_model": "passed, rtol 1e-12, atol 1e-7",
        "contribution_convention": "Crude-steel equivalents allocated by hot-metal source, common scrap/yield; pro rata when the site ceiling binds. No ceiling binds centrally.",
        "public_rerun_medians_at_selected_bf1_split": medians,
        "hot_pixel_comparison": contrast.to_dict(orient="records"),
        "coverage_project_run": coverage,
        "spatial_counts_project_8_july": masks,
        "oat_date_bounds": [changes["bf1"]["support_start"], changes["bf1"]["support_end"]],
        "oat_date_bounds_status": "Exploratory rank-split profile support, not a confidence interval; not the no-reduction stress case.",
        "largest_oat_driver": str(sensitivity.iloc[0].parameter),
        "one_at_a_time_rows": len(sensitivity),
        "retained_results": {
            "public_pixel_processing": "not rerun; committed derived table recounted",
            "public_eight_block_p": "0.274 retained from prior presentation comparison; source experiment table absent",
            "historical_bf2_backtest": "reported only, detailed W1/W2 tables absent",
            "all_feature_split_date_range": "1.06–1.45 Mt retained from prior figure; full public sensitivity table absent",
        },
        "pipeline_test_summary_retained": tests,
        "generated_figures": GENERATED,
        "input_sha256": {
            str(p.relative_to(ROOT)).replace("\\", "/"): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(DATA.glob("project_*"))
        },
    }
    (DATA / "numerical_audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "figures": GENERATED,
                "h2_mt": audit["central_h2_tonnes"] / 1e6,
                "monthly_kt": [round(x / 1000) for x in audit["monthly_central_tonnes"]],
                "largest_oat_driver": audit["largest_oat_driver"],
                "coverage": coverage,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
