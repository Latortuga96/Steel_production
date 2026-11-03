"""Assemble the 17-slide investigation and themed technical appendix.

Reuses the archived source and original figures without modifying them.
Run after build_final_figures.py; all generated quantities come from its audit.
"""

import csv
import json
import re
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parents[1]
original = (HERE / "archive/pre_final_39slides.qmd").read_text(encoding="utf-8")
header, *old = re.split(r"(?m)^## ", original)
audit = json.loads((HERE / "data/final/numerical_audit.json").read_text())
assumptions = yaml.safe_load((HERE.parents[1] / "metadata/assumptions.yaml").read_text())
p = {key: value["base"] for key, value in assumptions["parameters"].items()}
hm = p["bf1_hot_metal_capacity_tpy"] * p["bf1_utilization_before"] / 365
charge = hm / (1 - p["scrap_fraction_of_metallic_charge"])
steel = charge * p["metallic_to_crude_yield"]
post = steel * (1 + p["bf1_utilization_after"] / p["bf1_utilization_before"])
pages = []


def controls_table():
    summary = json.loads((HERE / "data/public_rerun_summary.json").read_text(encoding="utf-8"))
    cells = []
    for unit in ["bf1", "control_west", "control_east"]:
        result = summary["changes"][unit]
        cells.append(
            f"<td>{result['bic_improvement']:.1f} / {result['block_permutation_p']:.3f}</td>"
        )
    return (
        '<table class="control-comparison"><thead><tr><th>Public run</th><th>BF1</th><th>Control W</th><th>Control E</th></tr></thead><tbody><tr><td>ΔBIC / p (4-view blocks)</td>'
        + "".join(cells)
        + "</tr></tbody></table>"
    )


TITLE_EDITS = {
    'Can satellites help when monthly production is unavailable?': 'Estimating steel production without monthly records',
    'BF1’s hot signal becomes rare after early September': 'Bright SWIR detections at BF1 become rare after early September',
    'BF1 declines sharply; BF2 has no equivalent regime change': 'BF1’s SWIR indicator drops; BF2 remains variable',
    'From satellite observations to a production scenario': 'Combine satellite timing with industrial assumptions',
    'Measuring SWIR activity around each furnace': 'Extracting a local SWIR contrast',
    '5 September leads the scan; significance is not established': 'BF1’s candidate change is near 5 September',
    'Converting assumed furnace loads into steel output': 'From assumed furnace loads to daily steel output',
    'The modeled BF1 reduction roughly halves monthly output': 'The assumed BF1 load reduction roughly halves monthly output',
    'BF2 load drives the largest tested production sensitivity': 'BF2 load matters most within the tested ranges',
    'Annual reporting puts the scenario in context': 'Annual production and the six-month scenario',
    '57 usable observations show the available monitoring cadence': '57 usable dates, with a median gap of three days',
    'Three priorities for validating production estimates': 'Testing tonnage, load assumptions and false alarms',
    'Satellite activity evidence and an auditable production scenario': 'Satellite activity and a conditional 1.16 Mt steel scenario',
    'A2 · 73 acquisitions; cloud screening determines usable views': 'A2 · 73 acquisitions before pixel screening',
    'A3 · After pixel checks, 57 of 73 dates are usable': 'A3 · 57 dates pass both furnace QA checks',
    'A4 · Q2 · Observations every 3 days; weekly review proposed': 'A4 · Median usable gap: 3 days; weekly review proposed',
    'B2 · Each furnace has its own zone and background': 'B2 · Furnace targets and local background rings',
    'B3 · 1. Measure a SWIR activity indicator': 'B3 · Extracting the SWIR indicator',
    'C1 · Full optical diagnostics: activity, controls and HMM': 'C1 · SWIR indicators, controls and HMM',
    'C2 · Scene by scene: the largest drop is at BF1': 'C2 · BF1 has the largest observed decline',
    'C3 · BF1 drop fits the idling; significance not established': 'C3 · BF1 change candidate and statistical support',
    'C4 · 2. Locate a candidate activity change': 'C4 · Scanning for one activity change',
    'C5 · Rank-based split and two-state optical model': 'C5 · Rank-based change scan and optical-state HMM',
    'C6 · Retrospective plausibility check (reported results)': 'C6 · Reported BF2 backtest results',
    'D2 · 3. Convert assumed load into daily steel': 'D2 · From assumed load to daily steel output',
    'D3 · 4. Sum daily scenarios into monthly tonnes': 'D3 · Daily rates and monthly production scenarios',
    'D4 · Assumed loads imply lower output after the split': 'D4 · Production under the assumed BF1 load change',
    'D6 · Daily site capping preserves the production total': 'D6 · Apply the site cap before monthly aggregation',
    'E1 · Scenario ranges do not establish tonnage accuracy': 'E1 · Production ranges under different assumptions',
    'E2 · Optical state read as operation: 41 % more': 'E2 · Mapping optical state to operation raises output by 41%',
    'E4 · Monthly view: BF1 falls about 2.5- to 5-fold, BF2 does not': 'E4 · BF1’s monthly median SWIR indicator falls 2.5- to 5-fold',
    'E5 · One-at-a-time endpoints (1/2)': 'E5 · Sensitivity to one input at a time (1/2)',
    'E6 · One-at-a-time endpoints (2/2)': 'E6 · Sensitivity to one input at a time (2/2)',
    'F1 · Reprocessing check: same best split with the default mask': 'F1 · Both runs select 5 September with the default mask',
    'F2 · Quality assurance: what is checked, and what is not': 'F2 · Pixel, sensitivity and reproduction checks',
    'F3 · Q3 · Limitations, ranked, and what would alleviate them': 'F3 · Limitations and tests to address them',
    'G1 · Steel output is only reported yearly, and 2023 was weak': 'G1 · Annual steel output for the Méditerranée reporting unit',
    'G3 · Annual-report comparison and boundary limits': 'G3 · Annual output and reporting boundaries',
    'G4 · Methods tested and options for further work': 'G4 · Methods tried and proposed follow-up tests',
    'G7 · Facility and control geometry': 'G7 · Furnace, plant and control polygons',
    'G8 · References and dated source records': 'G8 · References',
}


def add(title, body, notes, attrs=".final-main"):
    title = TITLE_EDITS.get(title, title)
    pages.append(
        f"## {title} {{{attrs}}}\n\n{body.strip()}\n\n::: {{.notes}}\n{notes.strip()}\n:::\n"
    )


def image(name, height, alt):
    return (
        f'<img class="evidence-figure" src="figures/{name}" alt="{alt}" style="height:{height}px">'
    )


def caption(text, appendix=None):
    link = f' <a href="#{appendix}">Technical detail ↗</a>' if appendix else ""
    return f'<div class="evidence-caption">{text}{link}</div>'


def labels(*names):
    return (
        '<div class="evidence-labels">'
        + " ".join(f'<span class="evidence-label {n.lower()}">{n}</span>' for n in names)
        + "</div>"
    )


add(
    "",
    """
<div class="opening-kicker">QAIrbon · Geospatial data science</div>
<div class="opening-title">Watching a Steel Plant<br>from Space</div>
<div class="opening-subtitle">Sentinel-2 observations and a conditional production estimate</div>
<div class="opening-period">Fos-sur-Mer · July–December 2023</div>
<div class="opening-meta"><span>Florian Teste</span><span class="opening-image-credit">Sentinel-2 L2A · 8 July 2023 · SWIR false colour</span></div>
""",
    """Opening · 25 seconds. This is a feasibility study for QAIrbon's steel-production monitoring objective. We first inspect the satellite observations, then ask how far it supports a production estimate. The central tonnage is conditional on industrial assumptions, not a measured result.

The background is a real supplied Sentinel-2 acquisition, data/20230708T102601, B12/B11/B8A with fixed display stretches, projected to UTM31N at 20 m. The gradient and orange glow are decorative; this is not a temperature map. Source: supplied Copernicus Sentinel-2 L2A data.

Transition: explain the missing industrial information.""",
    '.final-main .opening-cover .remote-cover background-color="#14213D" background-image="figures/cover_swir.png" background-size="auto 130%" background-position="right center" background-repeat="no-repeat"',
)

add(
    "Can satellites help when monthly production is unavailable?",
    labels("REPORTED")
    + """
<p class="main-lead">QAIrbon’s customers need steel-production estimates. At Fos-sur-Mer, two blast furnaces feed an integrated BF–BOF steelworks.</p>
<p class="study-window">Study window: <strong>July–December 2023</strong></p>
<div class="event-timeline">
<div><strong>December 2022</strong><span>BF2 reportedly idled</span></div>
<div><strong>April 2023</strong><span>BF2 reportedly restarted</span></div>
<div><strong>September 2023</strong><span>BF1 reportedly idled; exact day unknown</span></div>
</div>
<p class="main-takeaway">No monthly site production records were supplied or found.</p>
<p>The images show activity changes; estimating monthly steel output also requires industrial assumptions.</p>
"""
    + caption(
        "We fit the imagery first, then compare the candidate date with reported events [3,4].",
        "appendix-g",
    ),
    """Challenge · 60 seconds. State the customer's production-estimation objective and the three related questions: frequency, limitations, transferability. The six-month target is crude steel, whereas the observable assets are upstream blast furnaces.

The analyst knew the reported history. Event dates were not supplied to the imagery-only split fitting, but this is still a retrospective investigation, not a blind test. Reports identify months rather than an exact day. No site-level monthly labels means that a visually convincing change does not establish a production error metric.

Transition: locate the two assets that the satellite can observe.""",
)

add(
    "Two blast furnaces at Fos-sur-Mer",
    labels("MEASURED")
    + """
<div class="study-layout"><div class="study-location">
<img src="figures/map_locator.png" alt="Location of Fos-sur-Mer in southern France">
<strong>Gulf of Fos, France</strong><p>43.43° N · 4.89° E<br>Two blast furnaces<br>BF–BOF route</p>
</div><div>"""
    + image(
        "final/site_truecolour_swir.svg",
        515,
        "Supplied Sentinel-2 scene with true-colour and SWIR panels, accurately positioned BF1 and BF2 footprints, and 1 km scale bars",
    )
    + "</div></div>"
    + '<div class="swir-why"><h3>Why SWIR?</h3><p>Very hot materials can stand out in shortwave infrared, helping reveal changes in industrial activity.<br>Brightness also depends on reflected sunlight and surface properties.</p></div>'
    + caption(
        "8 July 2023 · supplied L2A imagery; 20 m display grid. BF1 orange, BF2 blue. Footprints: dated OSM [2]; locator: Natural Earth [8].",
        "appendix-b",
    ),
    """Study area · 45 seconds. Locate Fos-sur-Mer on the Mediterranean coast. On the two images, show the footprint of BF1 and BF2; labels point to the actual dated OSM footprints, not inferred hot spots. B11 and B12 have native 20 m resolution; visible bands are resampled for display.

The right panel uses B12/B11/B8A false colour. Explain the new inset: very hot materials can stand out in SWIR, but reflected sunlight and surface properties also affect brightness. These images do not directly measure temperature, furnace operating state or tonnes. Bright features can include hot-material handling near furnaces and the steelshop. A nearby bright target does not uniquely identify furnace operation or steel throughput. Scale bars use projected metre coordinates. Source imagery is the supplied 8 July scene; the original public-archive site maps remain in Appendix G.

Transition: inspect the same targets across time.""",
)

add(
    "BF1’s hot signal becomes rare after early September",
    labels("MEASURED")
    + '<p class="swir-band-legend">False-colour composite · <strong>Red = B12</strong> (SWIR) · <strong>Green = B11</strong> (SWIR) · <strong>Blue = B8A</strong> (near infrared)</p>'
    + image(
        "chips_bf.jpg",
        515,
        "Eight-date BF1/BF2 false-colour sequence: red B12, green B11, blue B8A; fixed display settings",
    )
    + """
<p class="main-takeaway">BF2 remains intermittently bright; BF1 also has an isolated bright event on 14 October.</p>
"""
    + caption(
        "Eight acquisition dates, including BF1’s 14 October event. Public L2A archive · common stretch · 380 m chips. SWIR brightness does not measure throughput.",
        "appendix-c",
    ),
    """Image sequence · 50 seconds. Read dates across the original sequence and compare BF1 with BF2. Preserve all eight original dates, including the inconvenient October BF1 event; these examples illustrate the behaviour and are not the complete sample. The next slide shows all usable observations.

The displayed RGB channels are red = B12, green = B11, blue = B8A. All three bands use the 20 m B12 display grid. Fixed per-channel upper display limits are 0.55, 0.45 and 0.40, clipped identically across dates. The colour images are not a B12−B11 difference map. The numerical indicator on the following slides is calculated separately from the bands.

These chips come from the earlier public-archive rendering in make_maps.py, not newly recoloured project-run scenes. A fixed stretch supports comparison, but this is hot-target-related radiometric behaviour, not temperature or tonnes. Brightness near the ROI can lie outside the furnace extraction zone.

Transition: replace selected images with the full observation series.""",
)

add(
    "BF1 declines sharply; BF2 has no equivalent regime change",
    labels("MEASURED", "INFERRED")
    + image(
        "final/activity_timeseries.svg",
        550,
        "Aligned BF1 and BF2 public-rerun scatter observations with shared axes, medians, selected split and externally reported September month",
    )
    + caption(
        "Public rerun: BF1 51 usable views, BF2 50; 50 joint dates. Hollow markers: no hot pixel detected. Gaps mark unsampled or rejected dates. Project-run medians differ (0.055 → 0.013).",
        "appendix-f",
    ),
    """Observed series · 65 seconds. Explain the shared scale before interpreting the scatter. Filled circles contain at least one threshold-defined hot pixel; hollow circles do not. The dashed date is the selected candidate, while the shaded month is an external report. Horizontal segments are sample medians, not a fitted continuous signal.

The public-rerun chart shows BF1 median 0.096 to 0.014, BF2 0.301 to 0.205 at the BF1 split. BF2 still has substantial scatter and a lower median; no equivalent one-change regime is preferred by its own model. The original supplied-image run has 57 joint dates and BF1 medians 0.055 to 0.013. Do not pool these runs. October 14 is a strong isolated BF1 value with six hot pixels and substantial scene cloud; it prevents a claim that BF1 is always optically dark after September.

Transition: explain exactly what was measured.""",
)

add(
    "From satellite observations to a production scenario",
    """
<div class="workflow-canvas">
<div class="workflow-evidence">
<div class="workflow-source workflow-satellite"><span class="evidence-label measured">MEASURED</span><h3>Satellite observations</h3><p>Sentinel-2 L2A · pixel QA<br>Background-adjusted B12 − B11</p><div class="workflow-date"><span class="evidence-label inferred">INFERRED</span><strong>BF1 candidate date · ≈5 Sep</strong><p>Change scan · BIC · block permutations</p></div></div>
<div class="workflow-source workflow-industry"><span class="evidence-label assumed">ASSUMED</span><h3>Industrial inputs</h3><p>Capacities · operating loads<br>Scrap · yield · daily site ceiling</p><div class="workflow-loads">BF1: before / residual after the change<br>BF2: constant central load</div></div>
</div>
<svg class="workflow-merge" viewBox="0 0 90 520" role="img" aria-label="Candidate change timing and industrial assumptions both enter the daily mass balance"><defs><marker id="workflow-arrow-head" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0,0 L7,3.5 L0,7" fill="none" stroke="#14213d" stroke-width="1.3"/></marker></defs><path d="M0 240 H38 V450 H0 M38 265 H85" fill="none" stroke="#14213d" stroke-width="2" marker-end="url(#workflow-arrow-head)"/></svg>
<div class="workflow-model"><span class="workflow-model-label">MODELED · DAILY CALCULATION</span><h3>Industrial mass balance</h3><ol><li><strong>Select the load regime</strong><span>Candidate date selects BF1’s<br>assumed before / after load.</span></li><li><strong>Calculate crude steel</strong><span>Hot metal → charge with scrap<br>→ apply metallic yield.</span></li><li><strong>Apply the site ceiling</strong><span>Combine both furnaces;<br>cap each day before summing.</span></li></ol></div>
<div class="workflow-sum"><span>Monthly<br>aggregation</span><svg viewBox="0 0 85 24" aria-hidden="true"><path d="M0 12 H76 M67 3 L76 12 L67 21" fill="none" stroke="#14213d" stroke-width="2"/></svg></div>
<div class="workflow-total"><span class="workflow-total-label">CONDITIONAL SCENARIO</span><strong>1.16<span>Mt</span></strong><p>Crude steel<br>July–December 2023</p></div>
</div>
<p class="workflow-caveat">Change timing is uncertain. Operating loads are assumed; monthly production accuracy is unknown.</p>
""",
    """Methodology overview · 40 seconds. Start with the two inputs on the left. The upper block contains measured Sentinel-2 radiometry and the candidate change timing inferred from its SWIR series. The date near 5 September remains uncertain; sensitivity to masks and features and the control results prevent a validated shutdown claim.

The lower block contains assumed capacities, operating loads, scrap, yield and the daily site ceiling. BF1 has before/after load regimes; BF2 load stays constant in the central scenario. These loads were not estimated from the satellite signal.

Follow both connections into the central daily calculation. The candidate date selects BF1's assumed load regime. The model converts hot metal into charge including scrap, applies metallic yield, combines furnace contributions and caps site output each day. Monthly aggregation gives the six-month total of 1.16 Mt at the right. Both timing and industrial assumptions affect this conditional result. Monthly production accuracy is unknown.

Transition: explain how the SWIR indicator is extracted.""",
    ".final-main .method-overview",
)

add(
    "Measuring SWIR activity around each furnace",
    labels("MEASURED")
    + """
<div class="extraction-layout"><div>"""
    + image(
        "final/spatial_extraction.svg",
        510,
        "Real supplied-image furnace masks with 40 m targets, 80–180 m background rings, excluded pixels and clear-target counts",
    )
    + """</div><div class="extraction-copy">
<h3>Target minus local background</h3>
<p class="proxy-equation">mean(top 3 B12 − B11 values)<br>− median(ring B12 − B11)</p>
<p>Cloud / bright-cloud screening;<br><strong>≥80% clear target pixels</strong> required.</p>
<p>Exclude mapped buildings and water from the background. Align grids and check valid pixels before extraction.</p>
</div></div>
<p class="main-takeaway">The reflectance proxy has no calibration to temperature, operating state or output.</p>
"""
    + caption(
        "Supplied scene, 8 July 2023. Reflected sunlight, possible thermal emission, atmospheric processing and nearby hot material can all contribute.",
        "appendix-b",
    ),
    """Indicator construction · 65 seconds. Start at the white dated OSM footprint. The orange target extends 40 m beyond it. The local reference is an 80–180 m ring, with neighbouring building exclusions, water and invalid/cloudy pixels removed. We average the three largest target B12−B11 values and subtract the ring median. Subtracting the ring median reduces a shared background offset. Seasonal changes and nearby heat sources can still affect the result.

The masks shown are calculated on the supplied reference grid, then reprojected only for this display. On this clear scene BF1 has 40/40 and BF2 43/43 clear target pixels. Original public-grid masks in the appendix have 44 and 46 target pixels; grid differences explain why they are not interchangeable. The 80% threshold is checked per target, not from the scene-wide cloud percentage alone.

L2A products express surface reflectance; hot-target emission can contaminate reflectance-like values. No radiometric calibration turns this indicator into physical temperature or load. Transition: collect one indicator value per usable date, then scan the series for a change.""",
)

add(
    "Detecting changes in satellite-derived activity",
    """
<div class="change-readable-layout"><div class="change-method">
<h3>How the scan works</h3><p class="change-source">Input: one SWIR contrast per usable date, from slide 7.</p>
<ol><li><strong>Rank observations</strong><span>Rank SWIR values to limit the influence of extremes.</span></li><li><strong>Scan possible splits</strong><span>One change vs no change; ≥8 views per side.</span></li><li><strong>Assess support</strong><span>BIC + block permutations; vary masks and features.</span></li></ol>
</div><div>"""
    + image("final/bf1_change_scan.svg", 450,
            "BF1 ranked SWIR observations, not raw proxy values; thicker 5 September candidate line and before/after fitted mean ranks")
    + """</div></div>
<div class="change-result-band"><div class="change-candidate"><span>CASE STUDY RESULT · BF1</span><strong>Candidate: early September 2023</strong><p>Best split between the 4 and 6 September views</p></div><div class="change-interpretation"><h3>Interpretation</h3><strong>Not statistically established</strong><p>ΔBIC = 9.2 · p = 0.056 / 0.122 (4 / 8-view blocks)<br>Candidate only; controls also show changes.</p></div></div>
"""
    + caption("Next: the candidate date selects BF1’s assumed load regime. Control and sensitivity diagnostics: Appendix C7.", "appendix-c-sensitivity"),
    """Change-detection method · 75 seconds. Explain the reusable procedure before its BF1 result. The purpose is to identify activity changes without supplying an event date to the fit, not to recover a known shutdown date. The analyst knew the reported history, so this remains retrospective rather than blind validation.

Connect this slide to the previous extraction: each usable acquisition supplies one background-adjusted SWIR contrast. The chart uses the supplied-image BF1 series only, 57 observations. Slide 5 showed the public-run radiometric series; the two runs and their values remain separate.

Slide 5 displays the original radiometric contrast; this chart displays normalized ranks. The temporal model ranks the 57 supplied-run contrasts from low to high, then divides the average ranks by 57. Values range from 1/57 to 1 when ranks are untied. This limits the influence of extreme magnitudes, but removes information about absolute SWIR amplitude. Each dot shows the rank of one observation, not its temperature or production. Horizontal lines are the fitted mean ranks on each side of the candidate. The model scans admissible splits, with at least eight usable observations per side, and minimizes the within-segment squared loss on the ranks. It then compares the one-change model against no change using BIC, assesses the scan with block permutations, and checks sensitivity to masks/features. These checks determine how far a candidate can be interpreted; selecting a date alone does not validate an industrial event. The method does not infer operating load.

For the BF1 case study, the leading split lies between the 4 and 6 September acquisitions. The chart marks 5 September as a representative midpoint, not an observed shutdown time. Delta BIC is 9.2, while block-permutation p-values .056 and .122 do not establish significance. Controls also change, and feature/mask choices move the candidate. All public hot-pixel counts and control statistics remain in Appendix C7; these descriptive comparisons are not independent validation.

Transition: carry the candidate date into the industrial model to select between assumed before/after BF1 loads.""",
)

add(
    "From a candidate change to two assumed production regimes",
    f"""
<p class="regime-input">From slide 8: early-September candidate → <strong>model switch on 5 September 2023</strong>.</p>
<div class="regime-comparison">
<div class="regime-panel"><h3>BEFORE THE CANDIDATE CHANGE</h3><div class="regime-loads"><div class="regime-bf1"><span>BF1 load</span><strong>{p["bf1_utilization_before"]:.0%}</strong></div><div class="regime-bf2"><span>BF2 load</span><strong>{p["bf2_utilization"]:.0%}</strong></div></div><div class="regime-rate"><strong>{steel * 2:,.0f}<span> t/day</span></strong><p>Modeled crude steel</p></div></div>
<svg class="regime-arrow" viewBox="0 0 60 24" aria-label="Switch between assumed load regimes"><path d="M4 12 H52 M43 3 L52 12 L43 21" fill="none" stroke="#14213d" stroke-width="2"/></svg>
<div class="regime-panel"><h3>AFTER THE CANDIDATE CHANGE</h3><div class="regime-loads"><div class="regime-bf1"><span>BF1 residual load</span><strong>{p["bf1_utilization_after"]:.0%}</strong></div><div class="regime-bf2"><span>BF2 load</span><strong>{p["bf2_utilization"]:.0%}</strong></div></div><div class="regime-rate"><strong>{post:,.0f}<span> t/day</span></strong><p>Modeled crude steel</p></div></div>
</div>
<div class="regime-assumption-heading">SHARED INDUSTRIAL ASSUMPTIONS · LOADS ARE NOT ESTIMATED FROM SWIR</div>
<div class="regime-assumptions"><div><strong>{p["bf1_hot_metal_capacity_tpy"]/1e6:.1f} Mt/year</strong><span>Hot-metal capacity per BF<br>2023 basis unverified</span></div><div><strong>{p["scrap_fraction_of_metallic_charge"]:.0%}</strong><span>Scrap / total<br>metallic charge</span></div><div><strong>{p["metallic_to_crude_yield"]:.0%}</strong><span>Metallic yield</span></div><div><strong>{p["steelshop_crude_capacity_tpy"]*p["steelshop_availability"]/1e6:.1f} Mt/year</strong><span>Effective steelshop ceiling<br>4.0 Mt/year × 90% availability</span></div></div>
<p class="regime-equation">Steel/day = min[combined hot metal/day × yield / (1 − scrap share), site ceiling/day]</p>
"""
    + caption(
        "Capacities, loads and conversion factors are assumed. The BF1 residual of 3% is a scenario convention, not measured shutdown production. Combine both furnaces before the daily cap; it does not bind in this central case. Detailed conversion: Appendix D2.",
        "appendix-d-daily",
    ),
    """Industrial scenario · 80 seconds. Start with the switch at the top. Slide 8 suggests an early-September activity change bracketed by the 4 and 6 September acquisitions. The model uses 5 September as the representative switch date. The satellite does not estimate the operating loads shown here.

Compare the two panels. Before the switch, the scenario assigns 75% load to both furnaces. After it, BF1 receives a 3% residual allowance while BF2 stays at 75%. These configurations give 9,089 and 4,727 modeled tonnes of crude steel per day, respectively. The 3% residual is a modeling convention, not observed output from an idled furnace.

Read the common assumptions below: 2.0 Mt/year per BF on an assumed hot-metal basis, 15% scrap as a share of total metallic charge, 94% metallic yield, and a 3.6 Mt/year effective site ceiling from 4.0 Mt/year times 90% availability. Exact 2023 capacities and the reported BF2 capacity basis remain unverified. These inputs come from the industrial references and the analyst's scenario file, not radiometric calibration.

The equation combines both hot-metal streams, divides by one minus the scrap share, applies yield, and caps total site steel each day. The central cap is 9,863 t/day, above both displayed rates, so neither is capped. Appendix D2 retains the per-furnace 4,110 → 4,835 → 4,545 t/day conversion. Furnace-specific steel equivalents are accounting allocations rather than measured separate steel streams.

Transition: aggregate the capped daily values into monthly scenarios and the six-month total.""",
)

add(
    "From daily load scenarios to monthly steel totals",
    labels("ASSUMED", "INFERRED")
    + '<p class="aggregation-lead">Sum the daily model from slide 9: <strong>BF1 load 75% → 3%; BF2 held at 75%.</strong></p>'
    + """
<div class="production-layout"><div>"""
    + image(
        "final/monthly_furnace_contributions.svg",
        445,
        "Daily-model monthly stacked crude-steel equivalents by furnace with totals 282, 282, 159, 147, 142 and 147 kt",
    )
    + f"""</div><div class="production-total"><strong>{audit["central_h2_tonnes"] / 1e6:.2f} Mt</strong><span>July–December<br>conditional scenario</span><p>BF1: {audit["bf1_h2_steel_equivalent_tonnes"] / 1000:.0f} kt<br>BF2: {audit["bf2_h2_steel_equivalent_tonnes"] / 1000:.0f} kt</p><p class="month-length-note">BF2 varies with month length, not a changing load.</p></div></div>
"""
    + caption(
        "Monthly output sums capped daily production. September mixes 4 days before and 26 after the candidate switch. Coloured components allocate steel equivalents by hot-metal source; they are not measured furnace-specific steel output.",
        "appendix-d",
    ),
    """Production trajectory · 60 seconds. Read the total above each bar, then explain the split of the two colours. BF2 has slightly different monthly contributions because months have different lengths. September includes four days before the midpoint split and the remaining days at BF1's residual allowance; the continuous daily integration matches the existing model.

The exact H2 result is 1,157,631.587 tonnes, rounded to 1.16 Mt. Orange and blue are steel-equivalent contributions by hot-metal source; the common scrap/yield is attributed pro rata. Where a daily site cap binds, both contributions are reduced by the same factor, preserving the total. No cap binds for central inputs. These components are not separately metered steel streams. Transition: test the assumptions driving this number.""",
)

add(
    "BF2 load has the largest effect within the tested ranges",
    '<p class="sensitivity-lead"><strong>Change one input at a time;</strong> keep all others at their central values.</p>'
    + '<div class="sensitivity-example"><span>BF2 load example</span><div><strong>55%</strong> → 0.935 Mt</div><div><strong>75%</strong> → 1.158 Mt</div><div><strong>90%</strong> → 1.316 Mt</div><span>381 kt full span</span></div>'
    + image("final/sensitivity_top_five.svg", 410,
            "Five largest one-input sensitivity spans with production endpoints in Mt and a central 1.16 Mt line")
    + caption(
        "Bars join modeled outcomes at the tested low/high inputs; the vertical line is the central scenario. These are not confidence intervals. Ranking depends on the chosen bounds; timing uses an exploratory profile. All ten factors: Appendix E7.",
        "appendix-e-tornado",
    ),
    """Sensitivity · 65 seconds. Each horizontal span recomputes H2 production at documented low and high values of one parameter. The vertical line is the 1.16 Mt central result. BF2 load matters most in this particular one-at-a-time comparison because BF2 contributes throughout the period. Scrap share and capacity also matter. The site nominal ceiling has no effect within its own tested bounds while other inputs remain central; lower availability does bind.

Purple varies the candidate date only, between 12 August and 14 September from the project's exploratory rank-split profile. These are not validated date bounds or a confidence interval. The original all-feature 1.06–1.45 Mt range, combined extremes 0.56–2.32 Mt and annual-fit 1.07–1.37 Mt answer different questions and remain in the appendix. The no-BF1-reduction stress changes the operating scenario itself. Its effect can exceed any single industrial row. Transition: place the conditional scenario in its annual reporting context.""",
)

add(
    "Comparing the scenario with annual reporting",
    """
<div class="annual-two-values"><div><span>REPORTED · FULL YEAR 2023</span><strong>2.40 Mt</strong><p>Méditerranée reporting unit [1]</p></div><div><span>MODELED · JULY–DECEMBER 2023</span><strong>1.16 Mt</strong><p>Fos-sur-Mer conditional scenario</p></div></div>
<div class="annual-residual"><strong>Conditional residual: 2.40 − 1.16 = 1.24 Mt for January–June</strong><p>Only if reporting boundaries match. This is subtraction, not an independent estimate.</p></div>
<p class="annual-reading">The published total provides reporting context.<br><strong>It cannot establish monthly production accuracy.</strong></p>
"""
    + caption("The reported and modeled boundaries may differ. The primary scenario was not fitted to the annual total. Monthly site production records remain unavailable.", "appendix-g-plausibility"),
    """Annual comparison · 55 seconds. There are two different quantities at the top: a published full-year reporting-unit total and our modeled six-month site scenario. Their reporting boundaries have not been shown to match. The comparison therefore supplies context, not a verified reconciliation.

The smaller residual is just 2.40 minus the rounded 1.16: approximately 1.24 Mt for January–June, conditional on common boundaries. It is not an independent H1 estimate. Even an exact annual match could hide large monthly errors. The primary model was not fitted to the annual total; the annual-constrained experiment is separate.

The later 4.0 Mt/year capacity reference dates from 2025, not a verified exact 2023 rating. Those source details remain in Appendix G3. Transition: quantity accuracy is one requirement; monitoring also depends on when usable observations arrive.""",
)

add(
    "Observation availability and detection delay",
    """
<h3 class="monitor-section-heading">Observation availability · supplied images, July–December 2023</h3>
<div class="monitor-kpis"><div><strong>57/73</strong><span>dates usable for both furnaces</span></div><div><strong>3 days</strong><span>median gap between usable dates</span></div><div><strong>10 days</strong><span>maximum usable gap in this period</span></div></div>
<div class="monitor-detection"><h3>Detection in the current retrospective method</h3><div><p><strong>≥8 usable views on each side</strong><br>Required by this single-change scan.</p><p><strong>≈3.5 weeks to collect 8 future views</strong><br>Observed median collection time, not alert delay.</p></div></div>
<p class="monitor-conclusion">Weekly indicator review is a proposal.<br><strong>Reliable alert latency has not been measured.</strong></p>
"""
    + caption("Cadence describes the observations; latency describes a detection system. The eight-view rule belongs to this offline test, not all possible detectors. Complete acquisition QA: Appendix A4.", "appendix-a-frequency"),
    """Monitoring cadence · 65 seconds. After the annual comparison, introduce the second operational question: whether usable observations arrive often enough for activity monitoring. Read only the three availability figures first. Of 73 supplied acquisitions, 57 pass joint furnace QA; usable gaps have a median of 3.007 days and a maximum of 10.001 days. These describe this collection, not guaranteed future coverage. The complete timeline is in Appendix A4.

Now separate data availability from detection. Our offline single-change scan requires at least eight observations on each side of a split. Eight future views take a median 24.4 days among eligible starts, about 3.5 weeks. This is collection time, not a measured alert latency. Other causal detectors could have different requirements; their false alerts, missed events and delays would need testing.

Weekly indicator review is a proposal with data-age/QA flags, not a validated weekly shutdown-alert service. Transition: the uncertainty in quantity and the untested alert behaviour lead to three separate validation tests.""",
)

add(
    "Testing activity detection, load assumptions and monthly output",
    """
<div class="validation-tests">
<div class="validation-test validation-activity"><span>01 · ACTIVITY CHANGE</span><h3>Test the detector</h3><p class="validation-current"><strong>Current result</strong>BF1 SWIR decline and an early-September change candidate.</p><p><strong>Required data</strong>Dated events, non-event periods and matched industrial controls.</p><div class="validation-metric">Measure false alerts,<br>event recall and delay.</div></div>
<div class="validation-test validation-loads"><span>02 · INDUSTRIAL LOADS</span><h3>Calibrate the mapping</h3><p class="validation-current"><strong>Current model</strong>Furnace loads, scrap and yield are assumed.</p><p><strong>Required data</strong>Plant process records linked to the satellite observations.</p><div class="validation-metric">Test the activity-to-load<br>mapping on held-out data.</div></div>
<div class="validation-test validation-tonnes"><span>03 · MONTHLY TONNAGE</span><h3>Measure prediction error</h3><p class="validation-current"><strong>Current result</strong>Conditional 1.16 Mt scenario; no monthly site ground truth.</p><p><strong>Required data</strong>Independent monthly production with matching site boundaries.</p><div class="validation-metric">Measure held-out MAE,<br>RMSE and bias.</div></div>
</div>
<p class="validation-next">Next: keep a plant out of calibration and evaluate these tests there.</p>
"""
    + caption("Proposed tests, not completed validations. Clouds, seasonality, mixed pixels and hot-material handling remain potential confounders.", "appendix-f"),
    """Validation plan · 60 seconds. Link each test to the preceding results. First, the SWIR decline and candidate date require independent event/non-event logs and matched controls; evaluate event recall, false alerts and causal detection delay. Month-only event labels constrain date accuracy and delay claims.

Second, the load assumptions require production/process measurements to test whether activity can identify utilization and other industrial inputs. A fitted mapping is not automatically transferable; evaluate it on held-out periods and sites. Scrap and metallic yield may need independent process records rather than inference from SWIR alone.

Third, the 1.16 Mt scenario requires independent monthly production records with matching reporting boundaries. Compare held-out MAE, RMSE and bias with transparent baselines. These are three different validation questions, not results already established by the code checks. Transition: the next slide shows how to reserve an entire plant for that evaluation.""",
)

add(
    "How to test the method at another BF–BOF plant",
    """
<p class="transfer-protocol">Proposed test · <strong>keep one plant out of calibration</strong>.</p>
<div class="transfer-diagram">
<svg class="transfer-connections" viewBox="0 0 1500 540" preserveAspectRatio="none" role="img" aria-label="Site data are split by plant. Training plants calibrate a frozen method. The reserved test plant is used only for evaluation with that frozen method."><defs><marker id="transfer-arrowhead" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8" fill="none" stroke="#14213d" stroke-width="1.3"/></marker></defs><g fill="none" stroke="#14213d" stroke-width="2" marker-end="url(#transfer-arrowhead)"><path d="M300 255 H350 V145 H420"/><path d="M350 255 V435 H420"/><path d="M810 145 H900"/><path d="M1110 155 H1150 V280 H1190"/><path d="M810 435 H1190"/></g></svg>
<div class="transfer-box transfer-data"><span>01 · PREPARE</span><h3>BF–BOF site data</h3><p>Assets + capacity units<br>SWIR series + pixel QA<br>Production records</p></div>
<div class="transfer-box transfer-training"><span>02 · CALIBRATE</span><h3>Training plants</h3><p>Fit the load mapping.<br>Set seasonal and control rules.</p></div>
<div class="transfer-box transfer-freeze"><h3>Freeze method</h3><p>Thresholds +<br>model settings</p></div>
<div class="transfer-box transfer-heldout"><span>EXCLUDED FROM CALIBRATION</span><h3>Reserved test plant</h3><p>Keep its outcomes out of fitting.</p></div>
<div class="transfer-test-input">Held-out observations</div>
<div class="transfer-box transfer-results"><span>03 · EVALUATE</span><h3>Test performance</h3><p>Monthly tonnage error<br>False alerts + delay<br>Event recall<br>Missing-data coverage</p></div>
</div>
"""
    + caption(
        "Monthly site production records are required and are not available here. Without them, test documented events and labeled non-event periods; monthly tonnage error remains unknown.",
        "appendix-g",
    ),
    """Transfer test · 60 seconds. Follow the data paths. Comparable BF–BOF site inputs are prepared with dated assets, verified capacity units, consistent pixel QA and independent production/process records. Reserve the test plant before fitting any model settings.

The upper branch uses training plants to calibrate operating-load mappings and choose seasonal/control rules. Freeze thresholds, features and model settings before evaluation. The lower branch keeps the reserved plant out of that fitting. Its observations and outcome records enter only the final test.

Both paths converge at evaluation: apply the frozen method to the unseen plant, then compare its scenarios and alerts with independent records. Access to such site-level production records is a prerequisite, not an available asset in this study. Seek monthly crude-steel and hot-metal totals, scrap/process records and dated event/non-event logs from operators or independently documented site-level reports with matching boundaries. Without monthly production, restrict the evaluation to documented events and labeled non-event periods; no monthly tonnage-error claim is possible. With enough plants, repeat the procedure leaving one entire plant out each time, fitting all settings only on the other plants. Report monthly tonnage errors, event recall, false alerts and detection delay, with missing-data coverage and uncertainty. This diagram describes a proposed protocol, not cross-site performance already established here. Reusable code still needs site-specific scientific checks. EAF and DRI require distinct observables and production mappings.

Transition: return to the observed BF1 change and the conditional steel scenario.""",
)

add(
    "Satellite activity evidence and an auditable production scenario",
    """
<div class="conclusion-lines">
<p><span class="evidence-label measured">MEASURED</span><strong>Satellite observations</strong> · A QA-screened SWIR indicator shows BF1’s early-September decline.</p>
<p><span class="evidence-label assumed">MODELED</span><strong>Production scenario</strong> · The daily model gives <strong>≈1.16 Mt</strong> under the stated industrial assumptions; the sensitivity analysis identifies which inputs matter most.</p>
<p><span class="evidence-label inferred">NEXT TEST</span><strong>Validation</strong> · Monthly accuracy needs independent site records; reliable alerts need event and non-event tests.</p>
</div>
<blockquote class="final-insight">Heat can roughly date a furnace change. The tonnes came from assumed loads; the imagery only set the date.</blockquote>
""",
    """Conclusions · 45 seconds. Start with the contributions. We extracted a quality-screened SWIR activity indicator, analyzed a candidate BF1 change and built a daily industrial calculation whose inputs and monthly totals can be audited. The 1.16 Mt result is conditional on those inputs; the sensitivity analysis identifies where further industrial information would most affect this scenario.

The candidate change is consistent with the reported September event at month-level precision. It is not a validated shutdown day. Independent monthly site records are needed to measure production accuracy, and separate event/non-event tests are needed to evaluate alerts.

The retained closing sentence has the same scope: imagery suggests the candidate timing; assumed loads determine the modeled rates. Timing also affects the total by selecting how long each assumed regime applies.""",
)

add(
    "",
    """
<div class="glow glow-sm"></div><div class="discussion-title">Thank you.</div>
<p class="discussion-subtitle">Questions &amp; discussion</p>
<p class="discussion-links"><a href="#appendix-index">Technical appendices A–G ↗</a><br><a href="#appendix-g-references">References ↗</a> · <a href="#appendix-f-reproduce">Reproducibility ↗</a></p>
""",
    "Discussion. Keep the technical appendix available for questions on radiometry, control behaviour, daily capping, uncertainty and reprocessing. Use the links to open the references or reproduction commands.",
    '.final-main .dark .discussion-cover background-color="#14213D"',
)

assert len(pages) == 17


def appendix(title, body, notes, anchor):
    add(title, body, notes, f'#{anchor} .final-appendix visibility="uncounted"')


appendix(
    "Technical appendices",
    """
<div class="appendix-index">
<div><a href="#appendix-a"><strong>A</strong> Satellite data and preprocessing</a></div>
<div><a href="#appendix-b"><strong>B</strong> SWIR physics and feature extraction</a></div>
<div><a href="#appendix-c"><strong>C</strong> Change detection and robustness</a></div>
<div><a href="#appendix-d"><strong>D</strong> Production modeling and assumptions</a></div>
<div><a href="#appendix-e"><strong>E</strong> Model comparison and sensitivity</a></div>
<div><a href="#appendix-f"><strong>F</strong> Reprocessing, validation and reproducibility</a></div>
<div><a href="#appendix-g"><strong>G</strong> Industrial context and references</a></div>
</div>
""",
    "Navigate by question. The 17-slide main investigation ends before this page. All original scientific plots and the archived 39-slide source remain available; supporting plots are organized once by subject.",
    "appendix-index",
)


def reuse(index, prefix, anchor, notes, extra=""):
    source = old[index - 1]
    heading, body = source.split("\n", 1)
    heading = re.sub(r"\s*\{.*\}\s*$", "", heading).strip()
    heading = {
        "Sentinel-2 measures; documents give context": "Data sources",
        "73 dates in six months; clouds decide which count": "73 acquisitions; cloud screening determines usable views",
        "Two simple tools turn noisy scenes into regimes": "Rank-based split and two-state optical model",
        "Central inputs are assumptions, not site measurements": "Assumed production inputs",
        "What we can claim, and what we cannot": "Supported findings and remaining unknowns",
        "A plant in transition: one furnace back, one down": "Reported furnace stops and restarts",
        "A sanity check against the annual report, not a validation": "Annual-report comparison and boundary limits",
        "Approaches tried, and promising ones not yet explored": "Methods tested and options for further work",
    }.get(heading, heading)
    body = re.sub(r"::: \{\.notes\}.*?\n:::\s*", "", body, flags=re.S)
    body = re.sub(r"\[Appendix[^\n]*\]\{\.eyebrow\} ?", "", body)
    body = body.replace("41 synthetic unit tests", "Pipeline and scenario unit tests")
    body = body.replace("50–57 usable views per furnace", "50–58 usable views per furnace")
    body = body.replace(
        "Controls flagged 3/4 times",
        "Vegetated controls flagged 3/4 tests (3/8 across all non-event controls)",
    )
    body = body.replace(
        "Gaps up to 10 d in summer, 22 d in winter", "Gaps up to 10 d in Jul–Dec, 22 d historically"
    )
    body = body.replace(
        "no labels exist to compute errors",
        "no monthly labels are available here to compute errors",
    )
    body = body.replace(
        "Event dates are kept out of all fitting.",
        "Reported dates are kept out of the primary imagery-only fit.",
    )
    body = body.replace(
        "They are compared only after the imagery results are saved.",
        "Historical windows and the optional annual fit use event context; neither is blind validation.",
    )
    body = body.replace(
        "With only 50–58 usable views per furnace, we deliberately choose **simple, fixed models** over elaborate fitted ones. The price: the fixed state model is not calibrated to an idle industrial site (see results).",
        "With 50–58 usable views per furnace, we use fixed models. The optical state model has no calibration for an idle industrial site (see results).",
    )
    body = body.replace("[Corroborated, not validated]{.h3}", "[Reported event month]{.h3}")
    body = body.replace("[We can claim]{.h3}", "[Supported findings]{.h3}")
    body = body.replace("[We cannot claim]{.h3}", "[Not established]{.h3}")
    body = body.replace("**Why divide by 0.85?** Hot metal supplies", "Hot metal supplies")
    body = body.replace(
        "Lowest and highest model each month, every assumption at its bound: not a plausible range, no probability attached.",
        "Lowest and highest model each month, with every assumption at its bound. This envelope has no assigned probability.",
    )
    body = body.replace(
        "The satellite-driven part: adjusted feature",
        "Changing the candidate date: adjusted feature",
    )
    inherited_edits = {
        'This is evidence of an **optical activity change**, not a confirmed shutdown day or a calibrated operating state.': 'The series suggests an **optical activity change**; the shutdown day and operating state remain unconfirmed.',
        'No transfer evidence': 'No cross-site evaluation',
        '[Promising, not yet explored]{.h3}': '[Proposed tests]{.h3}',
        'When during the year did it fall, and by how much each month? The reports do not say.': 'Monthly changes are not reported.',
        'Controls have no hot pixels, **but the change test flags them too**.': 'The change test also flags controls with no hot pixels.',
        'With 50–58 usable views per furnace, we use fixed models. The optical state model has no calibration for an idle industrial site (see results).': 'The fixed models use 50–58 usable views per furnace. The optical-state probabilities have not been calibrated against idle-site labels.',
        '[Is there one change in activity?]{.h3}': '[Single-change scan]{.h3}',
        '[How likely is a hot state each day?]{.h3}': '[Retrospective optical-state probabilities]{.h3}',
    }
    for old_text, new_text in inherited_edits.items():
        body = body.replace(old_text, new_text)
    appendix(f"{prefix} · {heading}", body + extra, notes, anchor)


reuse(
    32,
    "A1",
    "appendix-a",
    "Sources. Supplied imagery anchors the original run. Public L2A reprocessing and source documents provide separate observations and reported context. OSM identifies mapped buildings, not process activity or annual capacity. Preserve distinctions between reported values and analyst assumptions.",
)
reuse(
    33,
    "A2",
    "appendix-a-acquisitions",
    "It summarizes scene cloud cover, which differs from target-pixel QA. The new main timeline uses the supplied-image QA table to determine accepted dates.",
)
reuse(
    34,
    "A3",
    "appendix-a-coverage",
    "Joint usable dates are 57 of 73, distributed 13/10/10/9/7/8 across months. A rejected target observation does not imply the furnace was off.",
)
appendix(
    "A4 · Acquisition QA and offline collection time",
    image("final/acquisition_qa_timeline.svg", 430,
          "Complete supplied-image acquisition QA timeline with all 73 acquisitions, per-furnace acceptance and the longest gap")
    + '<div class="qa-appendix-facts"><p><strong>Supplied collection</strong><br>57/73 joint usable · gap median 3.007 d<br>90th percentile 5.000 d · maximum 10.001 d</p><p><strong>Eight future usable views</strong><br>24.4 d median collection time at eligible starts<br>Not a measured alert delay</p></div>'
    + caption("14 cloud-related rejected dates; 2 other QA/missing. Public rerun: 50 joint usable dates. Reported historical backtest: gaps up to 22 days. Missing views remain unknown."),
    "Acquisitions average about 2.5 days apart across 73 scenes in 184 days; joint usable views have a median gap about three days. The original weekly indicator and monthly scenario proposals remain unvalidated. Extra Landsat SWIR views and causal detectors are future tests, not demonstrated latency improvements. Eight future views take a median 24.4 days among eligible uncensored starts. Historical gaps up to 22 days are retained reported results.",
    "appendix-a-frequency",
)

reuse(
    29,
    "B1",
    "appendix-b",
    "SWIR physics. Original illustrative blackbody curves are retained. They are not a temperature inversion of these scenes: emissivity, subpixel area, reflected solar flux, atmospheric corrections and possible saturation remain unresolved. Band reflectance ratios differ from radiance ratios. TransitionZero [7] supplies prior motivation, not site-level validation.",
)
reuse(
    30,
    "B2",
    "appendix-b-masks",
    "Original mask visual retained on its original public display grid, with BF1 44 and BF2 46 target pixels. The supplied reference grid used by the fresh main-slide visual has 40 and 43 pixels. Do not swap counts across grids. Footprints are dated OSM; target extension is 40 m and background is 80–180 m with exclusions.",
)
reuse(
    6,
    "B3",
    "appendix-b-extraction",
    "Continuous bands are aligned to B12; categorical masks use nearest-neighbour resampling. Screen target pixels and local background before extracting the top-three contrast. The acceptance threshold applies to clear target coverage, not just scene metadata.",
)

reuse(
    22,
    "C1",
    "appendix-c",
    "Original public-rerun optical diagnostics retained, including vegetated controls and the HMM diagnostic. The near-one hot-state probability does not track known production regimes and must not be relabeled as calibrated furnace operation. Control shifts constrain specificity.",
)
reuse(
    10,
    "C2",
    "appendix-c-original-series",
    "Original simplified BF1/BF2 public-rerun series retained unchanged for provenance. The new main plot adds consistent scales, explicit run identifiers, before/after medians and the October exception. Neither plot is an independently calibrated production measurement.",
)
reuse(
    11,
    "C3",
    "appendix-c-statistics",
    "Candidate approximately 5 September; medians 0.055 to 0.013; delta BIC 9.2; p 0.056 and 0.122 for four/eight-view blocks. Features and masks move dates, and the analyst knew the reported history. Formal significance is not established.",
)
reuse(
    7,
    "C4",
    "appendix-c-rank-scan",
    "Ranking reduces the influence of outliers. Candidate selection scans admissible dates with at least eight views each side. Block permutations preserve some serial structure but do not resolve all multiple-feature or control-selection questions.",
)
reuse(
    31,
    "C5",
    "appendix-c-temporal",
    "Both temporal models are retained for comparison. The two-state HMM is a diagnostic of optical appearance and is not calibrated to operational states. Primary tonnage uses the candidate split plus industrial scenarios, not HMM probabilities.",
)
reuse(
    24,
    "C6",
    "appendix-c-backtest",
    "Reported historical backtest retained, not independently rerun: detailed W1/W2 result tables and full historical inputs are absent. BF2 decline candidate 14 December 2022 has delta BIC 21, p 0.014; restart candidate 5 April 2023 has delta BIC 5.6, p 0.19. Reports establish months, not exact days; search windows constrain dates. Controls also flag changes (3/4 vegetated, 3/8 all non-event controls). This is neither blind validation nor tonnage validation.",
)
appendix(
    "C7 · Timing depends on the variable and spatial mask",
    """
| Input / test | Date sensitivity | Status |
|---|---|---|
| Project adjusted proxy, mask variants | 27 Aug–7 Sep | Reproduced project sensitivity table |
| Project raw B12 | 15 Sep–25 Oct | Reproduced project sensitivity table |
| Public adjusted proxy, 20 / 40 / 60 m buffers | 16 Aug / 5 Sep / 13 Aug | Retained prior presentation comparison |
| Project rank-split profile | 12 Aug–14 Sep | Exploratory support, not a confidence interval |

Vegetated public-rerun controls also change: ΔBIC 20.8 / 28.3; four-view p = 0.002 / 0.012. Small amplitude does not establish a calibrated false-alarm rate.
"""
    + '<div class="change-secondary"><div>'
    + image("final/hot_pixel_contrast.svg", 270, "Retained public-rerun before/after hot-pixel frequencies for BF1 and BF2")
    + '</div><div><h3>Public rerun · separate diagnostic</h3>'
    + controls_table()
    + '<p>BF1 p = 0.274 with 8-view blocks (retained result; experiment table absent). Each control has its own best split date.</p></div></div>',
    "Avoid choosing the mask or spectral variable solely because its split agrees with the documented event. The public sensitivity experiments are retained because their full underlying experiment tables are not archived; project sensitivity is rerun and frozen. The tornado uses the project profile endpoints for timing.",
    "appendix-c-sensitivity",
)

reuse(
    5,
    "D1",
    "appendix-d",
    "Imagery supplies an exploratory activity-transition date; capacity, utilization, yield, scrap and site availability determine the conditional tonnage. No monthly labels calibrate this result.",
)
reuse(
    8,
    "D2",
    "appendix-d-daily",
    "Site ceiling applies after combining both furnaces and before monthly aggregation. BF1 residual load is assumed, not a measurement of an idled furnace producing 3% of nominal output.",
)
reuse(
    9,
    "D3",
    "appendix-d-monthly",
    "Exact daily integration uses the candidate time; shown day counts are rounded for explanation. The new contribution chart reconciles with engineering_months to numerical tolerance and uses a proportional allocation if the site ceiling binds.",
)
reuse(
    12,
    "D4",
    "appendix-d-original-production",
    "The 0.56–2.32 Mt span combines parameter and structural choices and has no probability interpretation. Do not call its envelope a confidence interval.",
)
appendix(
    "D5 · Assumed production inputs",
    """
| ID | Quantity | Low | Central | High |
|---|---|---:|---:|---:|
| A01 | BF1 hot-metal capacity (Mt/year) | 1.6 | 2.0 | 2.4 |
| A02 | BF2 hot-metal capacity (Mt/year) | 1.8 | 2.0 | 2.2 |
| A03 | BF1 active load | 55% | 75% | 90% |
| A04 | BF1 residual load | 0% | 3% | 15% |
| A05 | BF2 load | 55% | 75% | 90% |
| A06 | Metallic yield | 90% | 94% | 97% |
| A07 | Scrap / total metallic charge | 10% | 15% | 25% |

Exact 2023 BF1 rating is unverified. BF2’s reported capacity has an ambiguous hot-metal versus steel-equivalent basis. Scrap, yield and load are analyst scenario inputs.
""",
    "Source: metadata/assumptions.yaml. These bounds are documented scenario choices, not empirical distributions. A01 cites S03/S04 as context, not as confirmation of exact hot-metal rating. A02 assumes a hot-metal interpretation of the reported 2 Mt/year unit figure. Read the provenance notes before interpreting precision.",
    "appendix-d-assumptions",
)
appendix(
    "D6 · Daily site capping preserves the production total",
    """
| ID | Quantity | Low | Central | High |
|---|---|---:|---:|---:|
| A08 | Nominal site steel ceiling (Mt/year) | 3.8 | 4.0 | 4.6 |
| A09 | Steelshop availability | 75% | 90% | 100% |
| A10 | State mapping | Early supported split | 5 Sep candidate | No BF1 reduction stress |

1. Compute both hot-metal streams and common scrap/yield conversion each day.
2. Cap their **combined** steel equivalent by nominal ceiling × availability / 365.
3. Allocate any cap proportionally by hot-metal source, then aggregate monthly.

Central result: **184 days; zero days capped**. The proportional allocation is an accounting convention, not observed furnace-specific steel output.
""",
    "The current model's 4 Mt/year site reference is contextualized by a 2025 dossier; exact 2023 BOF capacity is unverified. Higher scenario capacity is a different ceiling, not overproduction beyond its own nameplate. A10 no-change is a structural stress, not equivalent to changing the split date inside the profile. The code checks a binding-cap case as well as the nonbinding central case.",
    "appendix-d-ceiling",
)

reuse(
    13,
    "E1",
    "appendix-e",
    "Three different uncertainty summaries retained unchanged. Combined scenario extremes are 0.56–2.32 Mt. All-feature date sensitivity 1.06–1.45 Mt is retained from prior results, with its full public sensitivity table absent. Conditional annual-fit range 1.07–1.37 Mt uses annual information separately. None is a confidence interval.",
)
reuse(
    37,
    "E2",
    "appendix-e-models",
    "M1 treating optical probability as operation gives about 1.63 Mt and is a diagnostic failure of state interpretation, not an alternative validated estimate. M0 gives about 1.51 Mt without imagery. M1_split gives about 1.16 Mt, conditional on the change-to-load mapping.",
)
appendix(
    "E3 · Production totals by model",
    image("fig_models.svg", 480, "Original M0, M1 and M1_split H2 model-total comparison")
    + caption(
        "The models use different activity-to-production mappings. Their spread does not measure prediction error."
    ),
    "Generated by make_figures.py from outputs/model_comparison.csv. Model totals do not establish an accuracy ranking without ground truth. M1's optical-state interpretation overstates sustained production relative to the assumed BF1 reduction scenario.",
    "appendix-e-original-totals",
)
reuse(
    36,
    "E4",
    "appendix-e-monthly-swir",
    "Monthly medians are descriptive aggregation of usable satellite views, not utilization fractions or monthly throughput measurements.",
)

with (HERE / "data/final/one_at_a_time_sensitivity.csv").open() as f:
    sensitivities = list(csv.DictReader(f))
for k, subset in enumerate([sensitivities[:5], sensitivities[5:]]):
    rows = [
        "| Input varied | Low input | High input | H2 at low / high input (Mt) |",
        "|---|---:|---:|---:|",
    ]
    for r in subset:
        rows.append(
            f"| {r['parameter'].replace('_', ' ')} | {r['low_input']} | {r['high_input']} | {float(r['output_at_low_tonnes']) / 1e6:.3f} / {float(r['output_at_high_tonnes']) / 1e6:.3f} |"
        )
    appendix(
        f"E{5 + k} · One-at-a-time endpoints ({k + 1}/2)",
        "\n".join(rows)
        + "\n\nAll other inputs remain central. Central H2 = 1.157632 Mt. Timing endpoints are an exploratory profile; no probability distribution is assigned.",
        "Endpoint values come from the same daily engineering model, not linear scaling. See the CSV for parameter IDs, source IDs, exact bounds and exact outputs. Low/high refers to the input value; the timing row can reverse the direction of production change. Unit tests independently recompute every row against engineering_months. The no-reduction structural stress is outside the timing row.",
        f"appendix-e-oat-{k + 1}",
    )

appendix(
    "E7 · Sensitivity to all ten tested inputs",
    image("final/sensitivity_tornado.svg", 560,
          "Complete ten-factor one-at-a-time tornado retained with low/high industrial inputs and timing profile")
    + caption("All other inputs fixed at central values. Scenario spans have no assigned probability. Timing bounds are exploratory, not a confidence interval."),
    "Full sensitivity chart retained. Main slide 11 shows its five largest spans; E5 and E6 list all endpoints. BF2 utilization has the largest span only within these tested bounds. Scrap increases modeled steel at fixed hot metal because metallic charge is hot metal divided by one minus the scrap share; a binding site cap can limit that effect.",
    "appendix-e-tornado",
)

reuse(
    35,
    "F1",
    "appendix-f",
    "Same best split under default masks is a reproducibility check across different grids/cloud masks, not independent validation. The fresh supplied-data pipeline is rerun; committed public observations are recounted. Public eight-block p 0.274 is retained from this prior comparison, as its detailed experiment table is absent.",
    '\n<div class="evidence-caption">Audit status: project pipeline reproduced; public pixel processing not rerun. Public 8-block p = 0.274 is retained; its source experiment table is absent.</div>\n',
)
reuse(
    23,
    "F2",
    "appendix-f-qa",
    "Full technical quality-assurance material retained. Passing pixel QA or code tests does not validate the production mapping. Numerical reproduction is distinct from observation physics, statistical specificity and external industrial accuracy.",
)
reuse(
    16,
    "F3",
    "appendix-f-limitations",
    "Full ranked limitation table retained, complementing the three priorities in the main narrative. In particular: no monthly labels, reflectance is not calibrated temperature, hot-state probability is not operation, and spatial/temporal confounding remains. Remedies are future work.",
)
reuse(
    39,
    "F4",
    "appendix-f-claims",
    "A plausible retrospective change and an auditable conditional scenario are defensible. Exact shutdown day, validated monthly tonnes, known absolute error and reliable weekly alerts are not established.",
)
appendix(
    "F5 · Reproducing the calculations",
    """
```sh
python -m qairbon_steel.cli all --config config.example.yaml
python presentation/quarto/scripts/freeze_final_inputs.py --run outputs
python presentation/quarto/scripts/build_final_figures.py --data data
python presentation/quarto/scripts/assemble_final_deck.py
quarto render presentation/quarto/slides.qmd
python presentation/quarto/scripts/render_review.py
```

Frozen input hashes: `data/final/source_manifest.json`. Numerical audit: `data/final/numerical_audit.json`. Scientific limitations: `SCIENTIFIC_QA.md`.

Public pixel reprocessing, detailed historical BF2 windows and the full prior public sensitivity experiments are **not independently reproduced** here.
""",
    "The pipeline and figure scripts use supplied local data and committed project/public summary tables. No monthly ground truth is fabricated. Full clean-copy reproduction is available through scripts/check_reproduction.py --data data. The final renderer needs installed Chrome and the existing Python Playwright tool; no presentation framework migration was introduced.",
    "appendix-f-reproduce",
)

reuse(
    27,
    "G1",
    "appendix-g",
    "Reporting-unit values are reported, not measured by this study, and unit boundaries may differ. The reference capacity is from 2025 and must not be presented as a verified 2023 BOF nameplate.",
)
reuse(
    28,
    "G2",
    "appendix-g-events",
    "December 2022 BF2 idling, April 2023 restart and September 2023 BF1 idling are reported at month precision. The analyst's prior knowledge prevents a blind-validation claim.",
)
reuse(
    38,
    "G3",
    "appendix-g-plausibility",
    "The implied H1 quantity is a subtraction conditional on matching reporting boundaries. Its envelope comes from industrial scenarios, not a measured monthly error model.",
)
reuse(
    25,
    "G4",
    "appendix-g-alternatives",
    "Additional thermal night observations, high-resolution imagery, SAR and atmospheric plumes are research options, not validated substitutes for site production labels. Steelmaking routes differ; sensor combinations require separate calibration.",
)
appendix(
    "G5 · Regional context",
    image("map_region.jpg", 510, "Original Gulf of Fos regional Sentinel-2 true-colour map")
    + caption("Public Sentinel-2 L2A imagery; Natural Earth [8]."),
    "Original map_region.jpg generated by make_maps.py region(). The new main site view uses supplied data and correctly positioned BF1/BF2 callouts; this wider map preserves regional context.",
    "appendix-g-region",
)
appendix(
    "G6 · Mapped industrial assets",
    image(
        "map_site.jpg",
        510,
        "Original true-colour and SWIR site views with dated OSM mapped industrial assets",
    )
    + caption(
        "Building names come from OSM [2]. The imagery does not independently identify each process."
    ),
    "Original make_maps.py site_views() image retained, including mapped sinter plant and control areas. Sinter plant naming comes from dated OSM source records, not an independent inference from spectral behaviour. Process attribution remains uncertain.",
    "appendix-g-site",
)
appendix(
    "G7 · Facility and control geometry",
    image("fig_site.svg", 480, "Original projected facility and control geometry plot")
    + caption(
        "Facility and control outlines: metadata/facilities.geojson; dated OSM provenance [2]."
    ),
    "Generated by make_figures.py from the committed footprint/control geometries. Geometry validity is separate from validation of the activity signal or capacity mapping.",
    "appendix-g-geometry",
)

refs = """
1. ArcelorMittal, *2023 Annual Report*, pp. 97 and 99 — reporting-unit crude steel.
2. OpenStreetMap contributors, ODbL — dated industrial building geometries and names.
3. SteelOrbis, 13 October 2023 — reported furnace-event context.
4. S&P Global, 13 March 2023 — reported BF2 restart context.
5. Company industrial dossier (2025), pp. 6 and 14 — later site-capacity context.
6. Global Energy Monitor, Fos-sur-Mer plant registry — contextual asset listing.
7. TransitionZero, *The Spotlight Effect* (2021) — prior satellite industrial-monitoring work.
8. Copernicus Sentinel-2 L2A data (ESA); Natural Earth — imagery and locator context.
"""
appendix(
    "G8 · References and dated source records",
    refs
    + "\nSource URLs, dates and boundary notes: `metadata/sources.csv`; supporting documents: `docs/`. ",
    "Bibliography preserved from the original deck. Refer to metadata/sources.csv for exact dated source URLs and notes. Later references contextualize capacity but do not validate a 2023 monthly trajectory. Source numbers remain stable throughout the deck.",
    "appendix-g-references",
)

text = header + "\n" + "\n".join(pages)
(HERE / "slides.qmd").write_text(text, encoding="utf-8")
(HERE / "presenter_notes.md").write_text(
    "# Presenter notes\n\nMain investigation: 17 slides, followed by themed appendices. All timings are suggestions.\n\n"
    + "\n\n".join(
        f"## {i}. "
        + p.split("\n", 1)[0][3:]
        + "\n\n"
        + p.split("::: {.notes}\n")[1].rsplit("\n:::", 1)[0]
        for i, p in enumerate(pages, 1)
    )
    + "\n",
    encoding="utf-8",
)
(HERE / "notes_presentateur.md").write_text(
    (HERE / "presenter_notes.md").read_text(encoding="utf-8"), encoding="utf-8"
)
print(f"Assembled 17 main slides + {len(pages) - 17} appendix slides.")
