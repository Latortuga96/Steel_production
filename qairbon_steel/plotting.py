"""Publication figures: restrained typography, genuine units and vector copies."""

from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from shapely.geometry import shape

from .preprocess import pixel_quality


def extended_figures(states, monthly, config):
    """Optical probability diagnostics, model comparisons, and persistent locations."""
    style()
    out = config["output_dir"] / "figures"
    fig, axs = plt.subplots(2, 2, figsize=(10, 5.6), sharex=True, sharey=True)
    for ax, unit in zip(axs.flat, ["bf1", "bf2", "control_west", "control_east"]):
        d = states[states.facility == unit]
        dates = pd.to_datetime(d.date)
        ax.plot(
            dates,
            d.baseline_high_anomaly_probability,
            ".",
            c="#9ba7ad",
            label="Independent emissions",
        )
        ax.plot(
            dates,
            d.high_anomaly_probability,
            "o-",
            ms=2.5,
            lw=1,
            c=COLORS[unit],
            label="HMM, assumed 14-day dwell",
        )
        ax.fill_between(
            dates,
            d.probability_sensitivity_low,
            d.probability_sensitivity_high,
            color=COLORS[unit],
            alpha=0.16,
            label="3-30 day dwell sensitivity",
        )
        ax.set_title(unit.replace("_", " ").upper())
        ax.set_ylim(-0.04, 1.04)
        ax.xaxis.set_major_locator(mdates.MonthLocator())
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
        ax.set_ylabel("High-anomaly probability")
    axs[0, 0].legend(fontsize=6.5, loc="lower left")
    fig.suptitle(
        "Assumed optical-state likelihoods | persistent hot activity does not prove BF output",
        fontsize=11,
    )
    fig.tight_layout()
    save(fig, out / "optical_state_probabilities")
    compare = pd.read_csv(config["output_dir"] / "model_comparison.csv")
    fig, ax = plt.subplots(figsize=(9.2, 4.1))
    x = np.arange(len(monthly))
    low = monthly.estimated_steel_tonnes_low.to_numpy() / 1000
    high = monthly.estimated_steel_tonnes_high.to_numpy() / 1000
    ax.fill_between(
        x,
        low,
        high,
        color="#087f8c",
        alpha=0.15,
        label="Conditional envelope incl. state-to-load ambiguity",
    )
    for model, color, label_ in [
        ("M0", "#8996a1", "M0: assumed site utilization 75%"),
        ("M1", "#c76b30", "Optical-to-operation diagnostic (rejected as primary)"),
        ("M1_split", "#087f8c", "M1 primary: lower BF1 load after proxy change"),
    ]:
        d = compare[(compare.model == model) & (compare.scenario == "central")]
        ax.plot(x, d.crude_steel_tonnes.to_numpy() / 1000, "o-", c=color, label=label_)
    ax.set_xticks(x, [pd.Timestamp(m).strftime("%b") for m in monthly.month])
    ax.set_ylabel("Crude steel (thousand tonnes / month)")
    ax.set_ylim(bottom=0)
    ax.set_title("Absolute tonnage depends on unvalidated operating-load assumptions")
    ax.legend(fontsize=8, loc="lower left")
    ax.grid(axis="y", alpha=0.2)
    fig.tight_layout()
    save(fig, out / "model_comparison")
    persistence = pd.read_csv(config["output_dir"] / "hotspot_persistence.csv")
    fig = plt.figure(figsize=(9.8, 4.0))
    grid = fig.add_gridspec(1, 3, width_ratios=[1, 1, 0.055], wspace=0.55)
    axs = [fig.add_subplot(grid[0, 0]), fig.add_subplot(grid[0, 1])]
    for ax, unit in zip(axs, ["bf1", "bf2"]):
        d = persistence[(persistence.facility == unit) & (persistence.clear_acquisitions >= 10)]
        c = ax.scatter(
            d.x_bin_m, d.y_bin_m, c=d.hot_fraction, cmap="inferno", vmin=0, vmax=1, s=70, marker="s"
        )
        ax.set_aspect("equal")
        ax.set_title(unit.upper() + " | repeatedly observed locations")
        ax.ticklabel_format(useOffset=False, style="plain")
        ax.tick_params(labelsize=7)
        ax.set_xlabel("UTM 31N easting (m)")
        ax.set_xlim(d.x_bin_m.min() - 20, d.x_bin_m.max() + 20)
        ax.set_ylim(d.y_bin_m.min() - 20, d.y_bin_m.max() + 20)
        ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(3))
        ax.set_ylabel("Northing (m)")
    fig.colorbar(
        c, cax=fig.add_subplot(grid[0, 2]), label="Fraction of clear acquisitions with hot anomaly"
    )
    fig.subplots_adjust(left=0.11, right=0.88, bottom=0.19, top=0.87)
    save(fig, out / "hotspot_persistence")


COLORS = {
    "bf1": "#c76b30",
    "bf2": "#087f8c",
    "steelshop": "#765596",
    "sinter": "#8c7735",
    "control_west": "#468340",
    "control_east": "#536c77",
}


def style():
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 9,
            "axes.titlesize": 11,
            "axes.labelsize": 9,
            "legend.fontsize": 8,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "figure.facecolor": "white",
            "savefig.facecolor": "white",
            "svg.fonttype": "none",
        }
    )


def save(fig, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path.with_suffix(".png"), dpi=300, bbox_inches="tight")
    fig.savefig(path.with_suffix(".svg"), bbox_inches="tight")
    plt.close(fig)


def rgb(scene):
    return (
        np.clip(np.stack([scene.bands[b] for b in ["B04", "B03", "B02"]], axis=-1) / 0.30, 0, 1)
        ** 0.75
    )


def map_figures(scenes, facilities, config):
    style()
    out = config["output_dir"] / "figures"
    scene = (
        next(s for s in scenes if s.acquisition == "20230708T102601")
        if any(s.acquisition == "20230708T102601" for s in scenes)
        else scenes[0]
    )
    extent = [scene.bounds.left, scene.bounds.right, scene.bounds.bottom, scene.bounds.top]
    fig, axs = plt.subplots(1, 2, figsize=(10, 4.0), gridspec_kw={"width_ratios": [1.6, 1]})
    axs[0].imshow(rgb(scene), extent=extent)
    axs[0].set_title("Facility attribution | 8 July 2023 RGB")
    for unit, f in facilities.items():
        geom = shape(f["geometry"])
        axs[0].add_patch(
            Polygon(np.array(geom.exterior.coords), fill=False, edgecolor=COLORS[unit], lw=1.5)
        )
        c = geom.centroid
        axs[0].annotate(
            unit.replace("control_", "ref "),
            (c.x, c.y),
            xytext=(5, 5),
            textcoords="offset points",
            fontsize=7,
            color=COLORS[unit],
            bbox={"facecolor": "white", "alpha": 0.85, "edgecolor": "none", "pad": 1},
        )
    # Scale bar is approximate WGS84 local longitude distance, not screen pixels.
    x0, y0 = 4.865, 43.4215
    x1 = x0 + 500 / (111320 * np.cos(np.deg2rad(y0)))
    axs[0].plot([x0, x1], [y0, y0], lw=3, c="#152f42")
    axs[0].text((x0 + x1) / 2, y0 + 0.0004, "500 m", ha="center", fontsize=8)
    axs[0].annotate(
        "N",
        xy=(0.95, 0.92),
        xytext=(0.95, 0.72),
        xycoords="axes fraction",
        ha="center",
        arrowprops={"arrowstyle": "->", "color": "#152f42"},
        fontsize=10,
    )
    axs[0].set_xlabel("Longitude (WGS84)")
    axs[0].set_ylabel("Latitude (WGS84)")
    axs[0].tick_params(labelsize=7)
    axs[0].ticklabel_format(useOffset=False)
    axs[1].imshow(scene.bands["B12"], extent=extent, vmin=0, vmax=1.5, cmap="inferno")
    for unit in ["bf1", "bf2"]:
        geom = shape(facilities[unit]["geometry"])
        axs[1].plot(*np.array(geom.exterior.coords).T, c=COLORS[unit], lw=1.4)
        axs[1].contour(
            scene.masks[unit],
            levels=[0.5],
            extent=extent,
            origin="upper",
            colors=[COLORS[unit]],
            linewidths=1,
        )
        axs[1].text(
            geom.centroid.x + 0.001, geom.centroid.y, unit.upper(), color=COLORS[unit], fontsize=8
        )
    axs[1].set_xlim(4.887, 4.8918)
    axs[1].set_ylim(43.4317, 43.4366)
    axs[1].set_title("SWIR B12 and BF extraction zones")
    axs[1].set_xlabel("Longitude")
    axs[1].ticklabel_format(useOffset=False)
    axs[1].tick_params(labelsize=7)
    for ax in axs:
        ax.set_aspect(1 / np.cos(np.deg2rad(43.435)))
    fig.text(
        0.5,
        0.01,
        "Industrial footprints: OSM 2018/2022, ODbL. References: interpreted unbuilt patches; coke/slag attribution unresolved.",
        ha="center",
        fontsize=7,
    )
    fig.tight_layout(rect=[0, 0.035, 1, 1])
    save(fig, out / "site_map")
    fig, axs = plt.subplots(2, 3, figsize=(10, 5.4))
    dates = ["20230708T102601", "20230827T102601", "20231016T103021"]
    for col, date in enumerate(dates):
        s = next((s for s in scenes if s.acquisition == date), scenes[0])
        qa = pixel_quality(s, config["preprocess"])
        for row in [0, 1]:
            axs[row, col].set_facecolor("#e9eef1")
        axs[0, col].imshow(rgb(s))
        axs[0, col].set_title(s.acquisition[:8] + " RGB")
        shown_cm = np.ma.masked_where(~np.isfinite(s.bands["B12"]), s.cm)
        mask_colors = plt.get_cmap("gray_r").copy()
        mask_colors.set_bad("#e9eef1")
        axs[1, col].imshow(shown_cm, vmin=0, vmax=1, cmap=mask_colors)
        axs[1, col].contour(qa["bright"], levels=[0.5], colors=["#e99b24"], linewidths=0.7)
        axs[1, col].set_title("CM | black = cloud", fontsize=10)
    for ax in axs.flat:
        ax.axis("off")
    fig.text(
        0.5,
        0.01,
        "Orange: supplementary bright-cloud test. Grey: missing spectral footprint. White within footprint: CM clear.",
        ha="center",
        fontsize=8,
    )
    fig.tight_layout(rect=[0, 0.04, 1, 1])
    save(fig, out / "qa_quicklooks")


def activity_figure(obs, changes, config, corroboration=None):
    style()
    fig, axs = plt.subplots(3, 2, figsize=(10.5, 7.0), sharex=True)
    for ax, (unit, d) in zip(axs.flat, obs.groupby("facility", sort=False)):
        good = d[d.usable]
        dates = pd.to_datetime(good.date)
        ax.plot(
            dates,
            good.topk_swir_difference,
            "o",
            ms=3,
            alpha=0.35,
            c=COLORS[unit],
            label="Raw top-3 SWIR difference",
        )
        ax.plot(
            dates,
            good.topk_background_excess,
            "o",
            ms=3,
            c=COLORS[unit],
            label="Minus local background median",
        )
        ax.plot(
            dates,
            good.background_swir_difference,
            color="#88939c",
            lw=0.8,
            label="Local background median",
        )
        rejected = d[~d.usable]
        ax.scatter(
            pd.to_datetime(rejected.date),
            np.full(len(rejected), -0.045),
            marker="x",
            s=13,
            c="#9ea7ad",
        )
        fit = changes[unit]
        if fit.get("change_date"):
            if fit["bic_improvement"] > 0:
                ax.axvline(pd.Timestamp(fit["change_date"]), c=COLORS[unit], ls="--", lw=1)
                ax.axvspan(
                    pd.Timestamp(fit["support_start"]),
                    pd.Timestamp(fit["support_end"]),
                    color=COLORS[unit],
                    alpha=0.07,
                )
        if unit == "bf1" and corroboration:
            # Documentary month is only drawn after imagery-only fitting.
            ax.axvspan(
                pd.Timestamp("2023-09-01"),
                pd.Timestamp("2023-10-01"),
                facecolor="none",
                edgecolor="#59636b",
                hatch="////",
                lw=0,
                label="Documentary September idling",
            )
        p = fit.get("block_permutation_p")
        label = (
            f"{unit.replace('_', ' ')} | n={fit['n']} | block p={p:.3f}"
            if p is not None and np.isfinite(p)
            else unit
        )
        ax.set_title(label, loc="left", fontsize=10)
        ax.grid(axis="y", alpha=0.15)
        ax.set_ylabel("Reflectance difference")
        ax.xaxis.set_major_locator(mdates.MonthLocator(interval=2))
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
        ax.set_xlim(pd.Timestamp("2023-06-28"), pd.Timestamp("2024-01-02"))
    handles, labels = axs[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=2, fontsize=8, bbox_to_anchor=(0.5, -0.01))
    fig.suptitle(
        "Industrial optical proxies and reference areas | observations, not tonnes", fontsize=13
    )
    fig.tight_layout(rect=[0, 0.08, 1, 0.96])
    save(fig, config["output_dir"] / "figures/swir_activity_timeseries")


def production_figure(monthly, config):
    style()
    fig, ax = plt.subplots(figsize=(8.4, 3.6))
    x = np.arange(len(monthly))
    y = monthly.estimate_tonnes.to_numpy() / 1000
    low = monthly.low_tonnes.to_numpy() / 1000
    high = monthly.high_tonnes.to_numpy() / 1000
    ax.bar(x, y, width=0.54, color="#087f8c", label="Base engineering scenario")
    ax.errorbar(
        x,
        y,
        yerr=[y - low, high - y],
        fmt="none",
        ecolor="#20374a",
        capsize=5,
        lw=1.3,
        label="Conditional scenario envelope",
    )
    ax.set_xticks(x, pd.to_datetime(monthly.month).dt.strftime("%b"))
    ax.set_ylabel("Thousand tonnes of crude steel")
    ax.set_title("Monthly steel production is conditional on capacities, utilization and yield")
    ax.legend(loc="upper right", frameon=False)
    ax.grid(axis="y", alpha=0.15)
    for i, value in enumerate(y):
        ax.text(i, value + 7, f"{value:.0f}", ha="center", fontsize=9)
    fig.tight_layout()
    save(fig, config["output_dir"] / "figures/monthly_production")


def sensitivity_figure(sensitivity, tornado, config):
    style()
    fig, axs = plt.subplots(1, 2, figsize=(10.5, 4.1), gridspec_kw={"width_ratios": [1, 1.3]})
    main = sensitivity[
        (sensitivity.kind == "grid") & (sensitivity.feature == "topk_background_excess")
    ]
    for i, buffer in enumerate(sorted(main.buffer_m.unique())):
        d = main[main.buffer_m == buffer].copy()
        valid = d.change_date.notna()
        ds = d.loc[valid]
        offsets = np.linspace(-0.15, 0.15, len(ds))
        axs[0].scatter(
            pd.to_datetime(ds.change_date),
            i + offsets,
            c=np.where(ds.bic_improvement > 0, "#c76b30", "#9aa3aa"),
            s=23,
        )
    axs[0].set_yticks(range(3), ["20 m", "40 m", "60 m"])
    axs[0].xaxis.set_major_locator(mdates.AutoDateLocator(minticks=3, maxticks=4))
    axs[0].xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
    axs[0].set_title("BF1 split-date sensitivity")
    axs[0].set_xlabel("Orange: BIC supports change; grey: no-change preferred")
    t = tornado.sort_values("span_tonnes", ascending=True)
    labels = {
        "bf1 hot metal capacity tpy": "BF1 capacity",
        "bf2 hot metal capacity tpy": "BF2 capacity",
        "bf1 utilization before": "BF1 higher utilization",
        "bf1 utilization after": "BF1 lower utilization",
        "bf2 utilization": "BF2 utilization",
        "metallic to crude yield": "Metal-to-steel yield",
        "scrap fraction of metallic charge": "Scrap fraction",
        "steelshop crude capacity tpy": "Steelshop ceiling",
        "steelshop availability": "Steelshop availability",
        "BF1 regime timing / no reduction": "Regime / no reduction",
    }
    ticklabels = [labels.get(p, p) for p in t.parameter]
    axs[1].barh(
        ticklabels,
        (t.high_output_tonnes - t.base_output_tonnes) / 1000,
        left=t.base_output_tonnes / 1000,
        color="#087f8c",
        alpha=0.85,
    )
    axs[1].barh(
        ticklabels,
        (t.base_output_tonnes - t.low_output_tonnes) / 1000,
        left=t.low_output_tonnes / 1000,
        color="#d89b69",
        alpha=0.85,
    )
    axs[1].axvline(t.base_output_tonnes.iloc[0] / 1000, c="#20374a", ls="--", lw=1)
    axs[1].set_xlabel("H2 crude steel (thousand tonnes)")
    axs[1].set_title("One-at-a-time engineering sensitivity")
    axs[1].tick_params(axis="y", labelsize=8)
    fig.tight_layout()
    save(fig, config["output_dir"] / "figures/qa_sensitivity")


def report_figures(scenes, facilities, obs, changes, config):
    """Figures designed at their final 7.1-inch printed width, not tiny thumbnails."""
    style()
    scene = next((s for s in scenes if s.acquisition == "20230708T102601"), scenes[0])
    extent = [scene.bounds.left, scene.bounds.right, scene.bounds.bottom, scene.bounds.top]
    fig, axs = plt.subplots(1, 2, figsize=(7.1, 2.6))
    ax = axs[0]
    ax.imshow(rgb(scene), extent=extent)
    for unit, f in facilities.items():
        geom = shape(f["geometry"])
        x, y = geom.centroid.coords[0]
        ax.plot(*np.array(geom.exterior.coords).T, color=COLORS[unit], lw=1.3)
        ax.annotate(
            unit.replace("control_", "ref "),
            (x, y),
            xytext=(4, 3),
            textcoords="offset points",
            fontsize=7,
            color=COLORS[unit],
            bbox={"facecolor": "white", "alpha": 0.85, "edgecolor": "none", "pad": 1},
        )
    ax.set_aspect(1 / np.cos(np.deg2rad(43.435)))
    ax.set_xticks([4.87, 4.89, 4.91])
    ax.set_yticks([43.425, 43.435, 43.445])
    ax.tick_params(labelsize=7)
    ax.ticklabel_format(useOffset=False)
    ax.set_xlabel("Longitude (WGS84)", fontsize=7)
    ax.set_ylabel("Latitude", fontsize=7)
    ax.set_title("8 July 2023 | facility map", loc="left", fontsize=9)
    ax = axs[1]
    ax.imshow(scene.bands["B12"], extent=extent, vmin=0, vmax=1.5, cmap="inferno")
    for unit in ["bf1", "bf2"]:
        geom = shape(facilities[unit]["geometry"])
        ax.plot(*np.array(geom.exterior.coords).T, c=COLORS[unit], lw=1.2)
        ax.contour(
            scene.masks[unit],
            levels=[0.5],
            extent=extent,
            origin="upper",
            colors=[COLORS[unit]],
            linewidths=0.7,
        )
        ax.text(geom.centroid.x + 0.001, geom.centroid.y, unit.upper(), c=COLORS[unit], fontsize=7)
    ax.set_xlim(4.8865, 4.893)
    ax.set_ylim(43.432, 43.4365)
    ax.set_aspect(1 / np.cos(np.deg2rad(43.435)))
    ax.ticklabel_format(useOffset=False)
    ax.tick_params(labelsize=7)
    ax.set_xlabel("Longitude (WGS84)", fontsize=7)
    ax.set_title("B12 | building + 40 m extraction", loc="left", fontsize=9)
    fig.tight_layout(pad=0.3)
    save(fig, config["output_dir"] / "figures/report_map")
    fig, axs = plt.subplots(2, 2, figsize=(7.1, 2.55), sharex=True)
    for ax, unit in zip(axs.flat, ["bf1", "bf2", "control_west", "control_east"]):
        d = obs[(obs.facility == unit) & obs.usable]
        dates = pd.to_datetime(d.date)
        ax.scatter(dates, d.topk_swir_difference, s=7, alpha=0.35, color=COLORS[unit])
        ax.scatter(dates, d.topk_background_excess, s=7, color=COLORS[unit])
        ax.plot(dates, d.background_swir_difference, c="#88939c", lw=0.6)
        fit = changes[unit]
        if fit.get("change_date") and fit["bic_improvement"] > 0:
            ax.axvline(pd.Timestamp(fit["change_date"]), c=COLORS[unit], ls="--", lw=0.8)
        if unit == "bf1":
            ax.axvspan(
                pd.Timestamp("2023-09-01"), pd.Timestamp("2023-10-01"), color="#83909b", alpha=0.10
            )
        ax.set_title(unit.replace("_", " ").upper(), loc="left", fontsize=8, pad=2)
        ax.xaxis.set_major_locator(mdates.MonthLocator(interval=2))
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
        ax.tick_params(labelsize=7)
        ax.grid(axis="y", alpha=0.1)
        ax.set_ylabel("SWIR proxy", fontsize=7)
    fig.tight_layout(pad=0.5, h_pad=0.3)
    save(fig, config["output_dir"] / "figures/report_activity")
