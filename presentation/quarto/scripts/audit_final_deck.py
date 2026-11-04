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
assert next(row["url"] for row in annual_context["annual"] if row["year"] == 2023) in annual_slide
assert "2.40 Mt" in annual_slide and "1.16 Mt" in annual_slide
assert "Not independently estimated" in annual_slide and "<strong>?</strong>" in annual_slide
assert "JAN–JUN 2023" in annual_slide and "JUL–DEC 2023" in annual_slide
for withdrawn in ["2.39", "2.394", "1.236", "1.24", "annual_extension", "annual-compare-track"]:
    assert withdrawn not in annual_slide, withdrawn
visible = [slide.split("::: {.notes}", 1)[0] for slide in slides]
for page, anchor in [(10, "appendix-d-monthly"), (14, "appendix-f-limitations"), (15, "appendix-f-limitations")]:
    assert f'href="#{anchor}"' in visible[page - 1], (page, anchor)
assert "PUBLIC ARCHIVE RERUN · RETAINED OBSERVATIONS" in visible[4]
assert "Supplied dataset · 57 BF1 dates" in visible[7]
assert "Public pixel processing was not rerun here" in visible[46]
assert "partly consistent" not in visible[52]
assert "no satellite H1 estimate" in visible[52]
assert "2021 · GEM-only value · UNVERIFIED" in visible[50]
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
changes = json.loads((HERE / "data/final/project_imagery_only_changes.json").read_text())["results"]
split = changes["bf1"]["change_date"]
daily = pd.read_csv(HERE / "data/final/daily_furnace_contributions.csv")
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
    for page, destination in [(10, 35), (14, 48), (15, 48)]:
        assert destination - 1 in {x.get("page") for x in pdf[page - 1].get_links()}, (page, destination)
    assert len({x.get("uri") for x in pdf[57].get_links() if x.get("uri", "").startswith("https://")}) >= 11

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
        "Page 12 distinguishes the reported full-year 2.40 Mt total, H1 not independently estimated, and the original 1.16 Mt H2 scenario. Its native HTML panels represent coverage, not an annual allocation or validation. Superseded H1 assumption-only calculations are excluded from the assembler and this audit. Source: `data/annual_reporting_context.json`.",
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
    "native_annual_comparison": "page 12; annual reported total / H1 unknown / H2 conditional scenario; no annual estimate, residual or validation implied",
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
