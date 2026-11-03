"""Deterministic, two-page English report built from computed artifacts."""

import json

import pandas as pd
from pypdf import PdfReader
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from .common import write_json

NAVY = colors.HexColor("#173448")
TEAL = colors.HexColor("#087f8c")
PALE = colors.HexColor("#eff5f6")
STYLES = {
    "title": ParagraphStyle(
        "title", fontName="Helvetica-Bold", fontSize=21, leading=24, textColor=NAVY, spaceAfter=5
    ),
    "deck": ParagraphStyle(
        "deck", fontName="Helvetica", fontSize=9, leading=12, textColor=TEAL, spaceAfter=8
    ),
    "body": ParagraphStyle(
        "body", fontName="Helvetica", fontSize=9, leading=12, textColor=NAVY, spaceAfter=6
    ),
    "section": ParagraphStyle(
        "section",
        fontName="Helvetica-Bold",
        fontSize=10.5,
        leading=13,
        textColor=TEAL,
        spaceBefore=8,
        spaceAfter=4,
    ),
    "small": ParagraphStyle(
        "small",
        fontName="Helvetica",
        fontSize=7.2,
        leading=9.3,
        textColor=colors.HexColor("#4b5e6a"),
        spaceAfter=5,
    ),
    "cell": ParagraphStyle("cell", fontName="Helvetica", fontSize=8.5, leading=11, textColor=NAVY),
    "head": ParagraphStyle(
        "head", fontName="Helvetica-Bold", fontSize=8.3, leading=11, textColor=colors.white
    ),
}


def p(text, style="body"):
    return Paragraph(text, STYLES[style])


def image(path, width=511):
    from PIL import Image as PILImage

    with PILImage.open(path) as im:
        height = width * im.height / im.width
    return Image(str(path), width=width, height=height)


def footer(canvas, doc):
    canvas.setStrokeColor(colors.HexColor("#dae3e8"))
    canvas.line(42, 32, A4[0] - 42, 32)
    canvas.setFont("Helvetica", 7)
    canvas.setFillColor(NAVY)
    canvas.drawString(
        42,
        21,
        "QAIrbon technical test | Fos-sur-Mer | 1 July-31 December 2023 | Conditional scenarios",
    )
    canvas.drawRightString(A4[0] - 42, 21, str(doc.page))


def build_report(config):
    out = config["output_dir"]
    s = json.loads((out / "summary.json").read_text(encoding="utf-8"))
    estimates = pd.read_csv(out / "monthly_production_estimates.csv")
    monthly = estimates.rename(
        columns={
            "estimated_steel_tonnes_central": "estimate_tonnes",
            "estimated_steel_tonnes_low": "low_tonnes",
            "estimated_steel_tonnes_high": "high_tonnes",
            "valid_scenes": "observation_count",
        }
    )
    comparison = pd.read_csv(out / "model_comparison.csv")
    coverage = pd.read_csv(out / "coverage.csv")
    cov = coverage[coverage.facility == "both_bfs"].iloc[0]
    tests = (
        json.loads((out / "test_summary.json").read_text(encoding="utf-8"))
        if (out / "test_summary.json").exists()
        else None
    )
    fit = s["bf1_change"]
    prod = dict(s["production"])
    prod.update(
        base_h2_tonnes=monthly.estimate_tonnes.sum(),
        low_h2_tonnes=monthly.low_tonnes.sum(),
        high_h2_tonnes=monthly.high_tonnes.sum(),
    )
    m0 = comparison[
        (comparison.model == "M0") & (comparison.scenario == "central")
    ].crude_steel_tonnes.sum()
    optical_total = comparison[
        (comparison.model == "M1") & (comparison.scenario == "central")
    ].crude_steel_tonnes.sum()
    sep = pd.read_csv(out / "spatial_separability.csv").iloc[1]
    sens = pd.read_csv(out / "sensitivity.csv")
    checks = pd.read_csv(out / "temporal_checks.csv")
    core = sens[sens.kind == "grid"]
    adjusted = core[core.feature == "topk_background_excess"]
    raw = core[core.feature == "b12_q95"]

    def date_label(value):
        return pd.Timestamp(value).strftime("%d %B").lstrip("0")

    adjusted_span = (
        f"{date_label(adjusted.change_date.min())}-{date_label(adjusted.change_date.max())}"
    )
    raw_span = f"{date_label(raw.change_date.min())}-{date_label(raw.change_date.max())}"
    p8 = checks[
        (checks.check == "permutation_block_size") & (checks.omitted.astype(str) == "8")
    ].block_permutation_p.iloc[0]
    test_text = (
        f"{tests['tests']} synthetic checks pass"
        if tests
        else "Synthetic checks are supplied; see test_results.xml for executed results"
    )
    story = [
        p("Fos-sur-Mer steel production", "title"),
        p("OBSERVATION AND INFERENCE  |  JULY-DECEMBER 2023", "deck"),
        p(
            "The BF1 SWIR activity proxy decreases in early September. We analyse 73 supplied Sentinel-2 L2A acquisitions near individual blast furnaces (BFs) and calculate monthly crude-steel scenarios from their inferred regimes, capacities and assumed loads."
        ),
        image(out / "figures/report_map.png"),
        p(
            "Source: 8 July RGB/SWIR; OSM buildings dated 2018/2022, ODbL [2]; company aerial layout cross-check [5]. Vegetated references are interpreted, not certified negatives. Coke, casting and slag attribution remain unresolved.",
            "small",
        ),
        p("Interpretable activity indicators", "section"),
        p(
            f"B11/B12 have <b>20 m native resolution</b>; supplied rasters are already geographic resamples. Preserve the B12 grid, average imagery and use nearest-neighbour masks. BF centroids are {sep.centroid_distance_m:.0f} m apart; buffered masks have no overlap, including one-pixel halos. Separate sampling is possible, but process isolation is unproven. Floats are already reflectance; <b>CM=0 is clear</b> despite its nodata tag."
        ),
        p(
            "Exclude cloud plus one pixel, footprint edges, outliers and bright B02/B8A cloud; require 80% clear target coverage. Two dates are empty. Compare B11/B12 quantiles, both normalized SWIR orientations, hot fraction and <b>top-three B12-B11 excess over a local ring</b> (primary). SWIR mixes reflected sunlight and possible hot-target emission; it is not temperature or utilization. Plateaus, clouds and one-pixel misregistration are tested separately."
        ),
        image(out / "figures/report_activity.png"),
        p(
            "Dots: raw top-three difference (faint) and background-adjusted proxy (solid); grey line: local background. Dashed: imagery-only split. BF1 grey shading: documentary September idling, added after fitting [1,3]. Separate vertical scales expose smaller seasonal reference-area changes.",
            "small",
        ),
        p("BF1 activity change", "section"),
        p(
            f"The two-sided rank scan finds BF1's strongest decrease near <b>{date_label(fit['change_date'])}</b>, between 4/6 September views: medians <b>{fit['median_before']:.3f} to {fit['median_after']:.3f}</b>; BIC improves {fit['bic_improvement']:.1f}. Block-permutation <b>p={fit['block_permutation_p']:.3f}</b> (eight-view blocks: {p8:.3f}). BF2 favours no change; controls shift too. The fixed optical HMM stays high after the BF1 decrease; this score calibration failure does not establish persistent heat or throughput."
        ),
        p(
            "Company records corroborate September idling [1], not an exact day. History was known to the analyst: date-independent fitting is <b>not blind validation</b>.",
            "small",
        ),
        PageBreak(),
        p("Steel output and monitoring feasibility", "title"),
        p("CONDITIONAL ENGINEERING SCENARIOS  |  TONNES OF CRUDE STEEL", "deck"),
        p(
            f"Regime-conditioned central H2 scenario: <b>{prod['base_h2_tonnes'] / 1e6:.2f} Mt</b>; combined conditional envelope <b>{prod['low_h2_tonnes'] / 1e6:.2f}-{prod['high_h2_tonnes'] / 1e6:.2f} Mt</b>. This includes alternative mappings from optics to operation/load; it is <b>not a confidence interval</b> or validated production prediction."
        ),
    ]
    rows = [
        [p(x, "head") for x in ["2023", "Central (tonnes)", "Low-high (tonnes)", "Usable BF dates"]]
    ]
    for r in monthly.itertuples():
        rows.append(
            [
                p(pd.Timestamp(r.month).strftime("%B"), "cell"),
                p(f"{r.estimate_tonnes:,.0f}", "cell"),
                p(f"{r.low_tonnes:,.0f}-{r.high_tonnes:,.0f}", "cell"),
                p(str(r.observation_count), "cell"),
            ]
        )
    t = Table(rows, colWidths=[86, 125, 187, 113])
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, PALE]),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    story += [
        t,
        Spacer(1, 5),
        p(
            "Usable dates require both BF extraction zones to pass pixel QA. Missing observations are never filled with zero. Model scenarios still assume monthly operating conditions; satellite sampling does not measure all-day utilization.",
            "small",
        ),
        p("Physical accounting and historical assumptions", "section"),
        p(
            "<b>Primary hot metal = sum(capacity x assumed load before/after the BF1 split x day fraction).</b> Crude steel = min[hot metal x yield/(1-scrap), steelshop ceiling], with residual BF1 low-state load. Apply the BOF ceiling daily, then sum months. Base: 2.0 Mt hot metal/year per BF, 75% active load, 3% BF1 residual, 94% yield, 15% scrap and 4.0 Mt/year chain ceiling at 90% availability. Loads are assumed, not learned; 2023 has 365 days."
        ),
        p(
            f"M1_split central maps the BF1 proxy split to lower conditional load; September company evidence corroborates this scenario. A diagnostic model treats optical HMM probability as operation (assumed 14-day dwell, 3-30 days tested; nearest view within five days). It gives <b>{optical_total / 1e6:.2f} Mt</b>, but is <b>rejected as primary</b>: its fixed score-to-state mapping stays high despite documented idling. M0, without satellites and with assumed 75% site utilization, gives <b>{m0 / 1e6:.2f} Mt</b>. The envelope varies capacities, loads, state mapping, timing, scrap, yield and BOF availability; high permits no BF1 reduction as a stress test."
        ),
        p("Validation and uncertainty", "section"),
        p(
            f"{test_text}, plus artifact consistency checks. The {len(core)} core mask/feature fits put the adjusted split at {adjusted_span}, raw B12 at {raw_span}; controls also shift. An assumed-prior simulation propagates engineering/state uncertainty without calibrated coverage. <b>No monthly steel labels were found: tonnage MAE/MAPE cannot be claimed.</b> The 2.4 Mt annual Mediterranee total includes Fos and Saint-Chely finishing [1]: Fos attribution is plausible, but this is no H2/monthly label and does not fit the primary scenario."
        ),
        p(
            "The 4 Mt/year reference is dated <b>2025</b>, provisionally applied to 2023. Historical BF ratings remain uncertain. The presentation adds an optional <b>annual-total fit of 1.07-1.37 Mt</b>: common load fitted to 2.35-2.45 Mt/year, fixed yield/scrap and September split. This conditional fit is not validation or a confidence interval. A reported 2022-23 BF2 backtest records a strong decrease (p=0.014) and weak restart (p=0.19), with controls also flagged; detailed run tables are absent, so these results have not been independently reproduced. Primary estimates do not use this fit or backtest."
        ),
        p("Monitoring and transfer", "section"),
        p(
            f"Both BFs are usable on <b>{int(cov['count'])}/73 dates ({cov['usable_percentage']:.1f}%)</b>; median gap <b>{cov['median_gap_days']:.1f} days</b>, p90 <b>{cov['p90_gap_days']:.1f}</b>, maximum <b>{cov['max_gap_days']:.1f}</b>. Review activity weekly and update production scenarios monthly. The retrospective scan uses future observations; live alert delays and daily tonnage accuracy remain untested."
        ),
        p(
            "Daytime images miss night-only/enclosed activity; thin cloud, shadow, mixing and season remain. Obtain operator monthly steel/hot-metal/scrap labels, full-year imagery and dated capacities; public archive reprocessing is described in presentation/quarto/. Test sequential alerts and site-held-out calibration. Thermal/SAR evidence may test cloud/process ambiguity but was not processed here. Transfer needs configurable projection and furnace lists, local geometry and labels; EAF/DRI require different observation/process models."
        ),
        p("Sources and reproduction", "section"),
        p(
            '[1] <link href="https://cdn.financialreports.eu/financialreports/media/filings/2267/2024/10-K/2267_10-k_2024-03-27_6b7bea0c-a2e9-4564-8bb6-e4f751ceef12.pdf" color="#087f8c">ArcelorMittal 2023 report, pp.97/99 (company-authored mirror inspected; SEC direct access unavailable)</link>. [2] <link href="https://www.openstreetmap.org/way/104514180" color="#087f8c">OSM contributors</link>, ODbL. [3] SteelOrbis, 13 Oct 2023. [4] S&amp;P, 13 Mar 2023. [5] <link href="https://france.arcelormittal.com/IMG/pdf/debatfbp-arcelormittal-dmo.pdf" color="#087f8c">Company industrial dossier (2025), pp.6/14</link>. [8] <link href="https://www.gem.wiki/ArcelorMittal_M%C3%A9diterran%C3%A9e_-_Fos_sur_Mer_steel_plant" color="#087f8c">GEM Fos registry</link>, current fields not backdated. [9] <link href="https://blog.transitionzero.org/hubfs/Analysis/The%2BSpotlight%2BEffect.pdf" color="#087f8c">TransitionZero, The Spotlight Effect (2021)</link>, methods/appendix. <link href="https://www.usgs.gov/faqs/what-are-band-designations-landsat-satellites" color="#087f8c">USGS</link> / Copernicus sensor specifications. Full dated dossier: metadata/sources.csv and docs/. Run: <b>python -m qairbon_steel.cli all --config config.example.yaml</b>.',
            "small",
        ),
    ]
    target = out / "report.pdf"
    doc = SimpleDocTemplate(
        str(target),
        pagesize=A4,
        leftMargin=42,
        rightMargin=42,
        topMargin=32,
        bottomMargin=42,
        title="Fos-sur-Mer steel production | July-December 2023",
        author="QAIrbon geospatial technical study",
    )
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    count = len(PdfReader(target).pages)
    if count > 2:
        raise ValueError(f"Report layout overflow: {count} pages; must be at most two")
    result = {"path": str(target), "pages": count, "language": "English"}
    write_json(out / "report_check.json", result)
    return result
