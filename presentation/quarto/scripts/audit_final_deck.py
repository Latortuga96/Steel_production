"""Audit figure preservation, numerical provenance and delivery completeness.

Requires a completed analysis, final figure build and rendered deck. This does
not replace visual review or establish accuracy against industrial truth.
"""

import ast
import hashlib
import json
import re
import shutil
from pathlib import Path

import numpy as np
import pandas as pd
import pymupdf as fitz
import yaml

from qairbon_steel.production import engineering_months

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def function(script, name):
    path = HERE / "scripts" / script
    tree = ast.parse(path.read_text(encoding="utf-8"))
    node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name)
    return f"scripts/{script}:{node.lineno} ({name})"


source = (HERE / "slides.qmd").read_text(encoding="utf-8")
slides = re.split(r"(?m)^## ", source)[1:]
annual_context = json.loads((HERE / "data/annual_reporting_context.json").read_text(encoding="utf-8"))
assert [(row["year"], row["mt"]) for row in annual_context["annual"]] == [(2022, 3.1), (2023, 2.4), (2024, 1.9)]
annual_slide = slides[11].split("::: {.notes}", 1)[0]
extension = json.loads((HERE / "data/annual_extension_summary.json").read_text())
annual_months = pd.read_csv(HERE / "data/annual_extension_monthly.csv")
annual_days = pd.read_csv(HERE / "data/annual_extension_daily.csv")
assert len(annual_days) == 365 and len(annual_months) == 12 and annual_days.date.is_unique
assert extension["annual_report_used_as_numeric_input"] is False
for relative, expected_hash in extension["source_sha256"].items():
    assert sha(ROOT / relative) == expected_hash
np.testing.assert_allclose(annual_days.total_crude_steel_tonnes.sum(), extension["annual_tonnes"], rtol=1e-12)
np.testing.assert_allclose(annual_months.total_crude_steel_tonnes.sum(), extension["annual_tonnes"], rtol=1e-12)
assert next(row["url"] for row in annual_context["annual"] if row["year"] == 2023) in annual_slide
for value in [2.4, extension["annual_tonnes"] / 1e6]:
    assert f'width:{value / 3 * 100:.6f}%' in annual_slide
for key in ["h1_tonnes", "h2_tonnes_unchanged", "annual_tonnes"]:
    assert f'{extension[key] / 1e6:.3f} Mt' in annual_slide
assert "MODEL ESTIMATE" in annual_slide and "REPORTED ACTUAL" in annual_slide
assert "remainder" not in annual_slide and "CALCULATED RESIDUAL" not in annual_slide
baseline = json.loads((HERE / "archive/figure_hashes.json").read_text())
inventory = []
maps = {
    "map_locator.png": "locator",
    "map_region.jpg": "region",
    "map_site.jpg": "site_views",
    "chips_bf.jpg": "chips",
    "map_zones.jpg": "zones",
}
legacy_script = (HERE / "scripts/make_figures.py").read_text(encoding="utf-8").splitlines()
for relative, expected in baseline.items():
    path = ROOT / relative.replace("\\", "/")
    assert path.is_file() and sha(path) == expected, f"Existing figure changed: {path}"
    name = path.name
    locations = [i for i, text in enumerate(slides, 1) if f"figures/{name}" in text]
    assert locations, f"Original figure missing from deck: {name}"
    if name in maps:
        generator = function("make_maps.py", maps[name])
        inputs = "Public L2A crops / dated OSM geometry; locator also uses Natural Earth"
        status = "retained original image; public pixels not reprocessed"
    elif name == "cover_swir.png":
        generator = function("make_cover_image.py", "main")
        inputs = "Supplied 20230708T102601 B12/B11/B8A; fixed stretch; UTM31N 20 m"
        status = "retained original supplied-image background"
    elif name == "fig_activity_main.svg":
        generator = function("make_main_activity.py", "main")
        inputs = "data/public_rerun_observations.csv and public_rerun_summary.json"
        status = "retained original public-rerun scatter"
    elif name == "fig_backtest.svg":
        generator = function("backtest_summary.py", "main")
        inputs = "Historical W1/W2 run observations and change summaries (not available locally)"
        status = "reported result; not independently reproduced"
    else:
        line = next(i for i, text in enumerate(legacy_script, 1) if f'save(fig, "{name}")' in text)
        previous = max(
            [i for i, text in enumerate(legacy_script[: line - 1], 1) if 'save(fig, "' in text]
            or [1]
        )
        generator = f"scripts/make_figures.py:{previous + 1}–{line} (top-level figure block)"
        inputs = {
            "fig_timeseries.svg": "Committed public-rerun observations, summary and states",
            "fig_bands.svg": "Retained hardcoded prior range endpoints; annual fit regenerated separately",
            "fig_annual.svg": "Reported 2019–2023 unit totals and 2025 reference capacity [1,5]",
            "fig_timeline.svg": "Reported industrial event months [3,4]",
            "fig_planck.svg": "Illustrative Planck-law curves, constants and band intervals",
            "fig_site.svg": "metadata/facilities.geojson; projected facility/control geometry",
            "fig_acquisitions.svg": "data/acquisitions.csv; 73 public acquisition/cloud records",
            "fig_coverage.svg": "outputs/coverage.csv; project usable-date aggregation",
            "fig_activity.svg": "outputs/monthly_production_estimates.csv; project monthly observed proxy",
            "fig_models.svg": "outputs/model_comparison.csv; M0/M1/M1_split scenario totals",
            "fig_models_monthly.svg": "outputs/model_comparison.csv; monthly M0/M1/M1_split scenarios",
            "fig_monthly.svg": "outputs/monthly_production_estimates.csv; central/low/high scenarios",
            "fig_plausibility.svg": "Project scenarios and reported annual 2.4 Mt; boundary-conditional subtraction",
        }[name]
        status = "retained original figure; see source inputs and scientific QA"
    inventory.append(
        {
            "figure": f"figures/{name}",
            "generator": generator,
            "inputs": inputs,
            "pages": locations,
            "status": status,
            "sha256": expected,
        }
    )

new = {
    "sensitivity_top_five": ("tornado_main", "Five largest rows from the unchanged one-at-a-time table; same Mt endpoints and central output"),
    "bf1_change_scan": ("change_explanation", "Frozen supplied-image BF1 contrasts, average ranks / n, existing candidate date and fitted mean ranks"),
    "activity_timeseries": (
        "time_series",
        "Committed public-rerun usable observations; medians recomputed at selected BF1 split",
    ),
    "hot_pixel_contrast": (
        "hot_pixel_comparison",
        "Committed public-rerun observations; hot-pixel presence recounted with explicit denominators",
    ),
    "monthly_furnace_contributions": (
        "production",
        "Supplied-run candidate date + metadata/assumptions.yaml + authoritative daily engineering balance",
    ),
    "sensitivity_tornado": (
        "tornado",
        "Assumption low/base/high bounds + project BF1 exploratory split profile; one input varied at a time",
    ),
    "acquisition_qa_timeline": (
        "qa_timeline",
        "Frozen supplied-run observations and scene_qa.csv; no public QA pooling",
    ),
    "site_truecolour_swir": (
        "scene_images",
        "Supplied 8 July bands; dated OSM footprints; projected metric display",
    ),
    "spatial_extraction": (
        "scene_images",
        "Actual supplied reference-grid masks and pixel QA; 8 July scene",
    ),
}
for name, (method, inputs) in new.items():
    path = HERE / f"figures/final/{name}.svg"
    assert path.is_file() and (HERE / f"review/plots/{name}.png").is_file()
    inventory.append(
        {
            "figure": f"figures/final/{name}.svg",
            "generator": function("build_final_figures.py", method),
            "inputs": inputs,
            "pages": [i for i, text in enumerate(slides, 1) if f"figures/final/{name}.svg" in text],
            "status": "new deterministic calculation / plot",
            "sha256": sha(path),
        }
    )

parameters = yaml.safe_load((ROOT / "metadata/assumptions.yaml").read_text())["parameters"]
central = {k: v["base"] for k, v in parameters.items()}
conversion = central["metallic_to_crude_yield"] / (1 - central["scrap_fraction_of_metallic_charge"])
bf2_day = central["bf2_hot_metal_capacity_tpy"] * central["bf2_utilization"] / 365 * conversion
assert len(extension["timing_scenarios"]) == 30
np.testing.assert_allclose(np.diff([row["annual_tonnes"] for row in extension["timing_scenarios"]]), -bf2_day, rtol=1e-10)
zero_bf2 = dict(central, bf2_utilization=0)
h1_reference = engineering_months(zero_bf2, None, "2023-01-01", "2023-04-01").crude_steel_tonnes.sum() + engineering_months(central, None, "2023-04-01", "2023-07-01").crude_steel_tonnes.sum()
np.testing.assert_allclose(h1_reference, extension["h1_tonnes"], rtol=1e-12)
changes = json.loads((HERE / "data/final/project_imagery_only_changes.json").read_text())["results"]
split = changes["bf1"]["change_date"]
daily = pd.read_csv(HERE / "data/final/daily_furnace_contributions.csv")
np.testing.assert_allclose(annual_days.loc[annual_days.date >= "2023-07-01", "total_crude_steel_tonnes"], daily.total_crude_steel_tonnes, rtol=1e-12)
monthly = pd.read_csv(HERE / "data/final/monthly_furnace_contributions.csv")
expected = engineering_months(central, split).crude_steel_tonnes
np.testing.assert_allclose(monthly.total_crude_steel_tonnes, expected, rtol=1e-12, atol=1e-7)
np.testing.assert_allclose(
    daily.groupby("month").total_crude_steel_tonnes.sum(), expected, rtol=1e-12, atol=1e-7
)
np.testing.assert_allclose(
    daily.bf1_crude_steel_equivalent_tonnes + daily.bf2_crude_steel_equivalent_tonnes,
    daily.total_crude_steel_tonnes,
    rtol=1e-12,
)
assert (daily.total_crude_steel_tonnes <= daily.daily_site_ceiling_tonnes + 1e-7).all()
oat = pd.read_csv(HERE / "data/final/one_at_a_time_sensitivity.csv")
timing = oat.loc[oat.parameter == "candidate_split_date"].iloc[0]
timing_caption = f"{timing.output_at_low_tonnes / 1e6:.3f}–{timing.output_at_high_tonnes / 1e6:.3f} Mt"
assert timing_caption in slides[35], "D4 timing caption must match the frozen profile"
for row in oat.itertuples():
    table_slide = slides[42] if row.parameter in oat.iloc[:5].parameter.values else slides[43]
    assert f"{row.output_at_low_tonnes / 1e6:.3f} / {row.output_at_high_tonnes / 1e6:.3f}" in table_slide
for row in oat.itertuples():
    for setting in ["low", "high"]:
        params, date = dict(central), split
        if row.kind == "satellite_timing":
            date = getattr(row, f"{setting}_input")
        else:
            params[row.parameter] = float(getattr(row, f"{setting}_input"))
        result = engineering_months(params, date).crude_steel_tonnes.sum()
        np.testing.assert_allclose(result, getattr(row, f"output_at_{setting}_tonnes"), rtol=1e-12)

reproduction = json.loads((ROOT / "outputs/clean_reproduction.json").read_text())
assert reproduction["status"] == "passed" and reproduction["tests_passed"] == 45
for relative, expected_hash in reproduction["source_code_sha256"].items():
    assert sha(ROOT / relative) == expected_hash, (
        f"Clean reproduction predates source change: {relative}"
    )
shutil.copyfile(ROOT / "outputs/clean_reproduction.json", HERE / "review/clean_reproduction.json")
layout = json.loads((HERE / "review/layout_qa.json").read_text())
assert layout["pdf_pages"] == len(slides) == 58 and layout["main_slides"] == 17
for key in [
    "missing_images",
    "broken_internal_links",
    "overflow",
    "browser_errors",
    "pdf_text_outside_page",
]:
    assert not layout[key], key
with fitz.open(HERE / "slides-preview.pdf") as pdf:
    assert len(pdf) == 58
    assert "Watching a Steel Plant" in pdf[0].get_text()
    assert "1.16 Mt" in pdf[9].get_text()
    assert "0.056" in pdf[7].get_text()
    assert "0.274" in pdf[31].get_text()
    assert "1.07" in pdf[38].get_text()
    # Chrome emits named internal destinations, not necessarily LINK_GOTO.
    links = pdf[16].get_links()
    assert {x.get("page") for x in links} >= {17, 49, 57}

assert sum(".final-main" in p.split("\n")[0] for p in slides) == 17
assert all('visibility="uncounted"' in p.split("\n")[0] for p in slides[17:])
assert all("::: {.notes}" in p for p in slides)
assert (
    "Heat can roughly date a furnace change. The tonnes came from assumed loads; the imagery only set the date."
    in source
)
assert "**À dire" not in source and "**Vigilance" not in source
for n in range(1, 59):
    assert (HERE / f"review/slides/slide-{n:02}.png").is_file()
shutil.copyfile(
    HERE / "review/slides/slide-09.png", HERE / "review/plots/industrial_mass_balance.png"
)

lines = [
    "# Figure inventory",
    "",
    "Original figures are byte-for-byte unchanged and each remains in the live presentation. Page numbers include the appendix. Source blocks/functions identify exact generators; retained prior outputs are not rebranded as new validation.",
    "",
    "| Figure | Generator | PDF page(s) | Inputs and status |",
    "|---|---|---|---|",
]
for row in inventory:
    lines.append(
        f"| `{row['figure']}` | `{row['generator']}` | {', '.join(map(str, row['pages']))} | {row['inputs']}. {row['status']}. |"
    )
lines.extend(
    [
        "",
        "The new editable industrial mass balance is native HTML in `scripts/assemble_final_deck.py` / `slides.qmd`, main page 9, with its quantities calculated from the assumption file. Its preview is `review/plots/industrial_mass_balance.png`.",
        "The native control-comparison table on appendix page 32 is generated by `scripts/assemble_final_deck.py` / `controls_table()` from `data/public_rerun_summary.json`. The transfer workflow on page 15 is editable HTML/CSS in the same assembler and `styles.css`.",
        "The annual reporting comparison on page 12 is editable HTML/CSS generated by `scripts/assemble_final_deck.py` / `annual_reporting_chart()`. `scripts/annual_extension.py` calculates an assumed H1 daily model without the reported annual total as a numeric input, adds unchanged frozen H2, and saves 365 daily/12 monthly rows. The two full-year bars share one zero-based Mt scale. H1 remains a post-hoc engineering assumption, not a satellite estimate or blind validation. Report sources: `data/annual_reporting_context.json`.",
        "",
        "Old sources remain in `archive/pre_final_39slides.qmd`; baseline hashes in `archive/figure_hashes.json`. Machine-readable inventory and checks: `review/scientific_audit.json`.",
    ]
)
(HERE / "FIGURE_INVENTORY.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
result = {
    "status": "passed",
    "original_figures_preserved_and_used": len(baseline),
    "new_python_figures": len(new),
    "native_mass_balance": "page 9; quantities calculated from assumptions; screenshot preview supplied",
    "native_annual_comparison": "page 12; reported annual actual versus post-hoc H1 engineering extension plus unchanged H2; 365 daily and 12 monthly rows; no annual benchmark numeric input; common zero-based Mt scale",
    "main_slides": 17,
    "appendix_slides": 41,
    "daily_rows": len(daily),
    "oat_rows_independently_recomputed": len(oat),
    "central_tonnes": float(expected.sum()),
    "unit_tests_passed": reproduction["tests_passed"],
    "clean_reproduction_tables": len(reproduction["compared_tables"]),
    "figures": inventory,
    "final_pdf_sha256": sha(HERE / "slides-preview.pdf"),
    "visual_review": "See SCIENTIFIC_QA.md; automated checks alone do not establish visual or scientific validity.",
}
(HERE / "review/scientific_audit.json").write_text(
    json.dumps(result, indent=2) + "\n", encoding="utf-8"
)
print(
    f"Audit passed: {len(baseline)} original figures preserved/used, {len(new)} new charts, 17+41 slides, 184 daily rows, {len(oat)} sensitivity rows, 45 tests and 11 reproduced tables."
)
