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


def annual_reporting_chart():
    """Distinguish an annual reported total from the six-month modeled scope."""
    context = json.loads((HERE / "data/annual_reporting_context.json").read_text(encoding="utf-8"))
    reported = next(row for row in context["annual"] if row["year"] == 2023)
    h2 = audit["central_h2_tonnes"] / 1e6
    return (
        '<div class="annual-scope-layout">'
        f'<div class="annual-known-total"><span>REPORTED · FULL YEAR 2023</span><strong>{reported["mt"]:.2f} Mt</strong><h3>Annual crude steel</h3><p>ArcelorMittal Méditerranée<br>reporting unit</p><div class="annual-report-period">JANUARY <i></i> DECEMBER</div></div>'
        '<div class="annual-study"><h3 class="annual-coverage-heading">Our analysis covers half the year</h3>'
        '<div class="annual-coverage"><div class="annual-unknown"><span>JAN–JUN 2023</span><strong>?</strong><h3>Not independently estimated</h3><p>No H1 satellite production estimate.</p></div>'
        + f'<div class="annual-h2"><span>JUL–DEC 2023</span><strong>{h2:.2f} Mt</strong><h3>Conditional model scenario</h3><p>Six monthly estimates.</p></div></div>'
        + '<div class="annual-time-axis"><span>JAN</span><span>APR</span><span>JUL</span><span>OCT</span><span>DEC</span></div>'
        + '<p class="annual-time-note">Widths show time coverage, not production volumes.</p></div></div>'
        + '<div class="annual-conclusion"><p class="annual-limit">Independent H1 output is missing.</p><p class="annual-explanation">The annual total alone cannot test our July–December estimate.</p></div>'
        + '<p class="annual-next">Next: analyze Jan–Jun imagery with assumptions fixed before annual comparison.</p>'
        + caption(f'<a href="{reported["url"]}">ArcelorMittal 2023 report</a> · Fos + Saint-Chély finishing. Equivalence to the modeled Fos boundary remains unverified.', "appendix-g-plausibility")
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
    'G3 · Annual-report comparison and boundary limits': 'G3 · Annual subtraction: a separate diagnostic',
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
    "",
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
    "",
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
    "",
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
    "",
)

add(
    "BF1 declines sharply; BF2 has no equivalent regime change",
    labels("MEASURED", "INFERRED")
    + '<p class="run-provenance public-run">PUBLIC ARCHIVE RERUN · RETAINED OBSERVATIONS</p>'
    + image(
        "final/activity_timeseries.svg",
        510,
        "Aligned BF1 and BF2 public-rerun scatter observations with shared axes, medians, selected split and externally reported September month",
    )
    + caption(
        "Public archive: BF1 51 views, BF2 50; 50 joint dates. Pixel processing not rerun here. Hollow markers: no hot pixel detected. Slide 8 uses the supplied dataset, not this series.",
        "appendix-f",
    ),
    "",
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
<div class="workflow-sum"><span>Sum by<br>month</span><svg viewBox="0 0 85 24" aria-hidden="true"><path d="M0 12 H76 M67 3 L76 12 L67 21" fill="none" stroke="#14213d" stroke-width="2"/></svg></div>
<div class="workflow-total"><span class="workflow-total-label">CONDITIONAL SCENARIO</span><strong>1.16<span>Mt</span></strong><p>Crude steel<br>July–December 2023</p></div>
</div>
<p class="workflow-caveat">Change timing is uncertain. Operating loads are assumed; monthly production accuracy is unknown.</p>
""",
    "",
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
    "",
)

add(
    "Detecting changes in satellite-derived activity",
    """
<div class="change-readable-layout"><div class="change-method">
<h3>How the scan works</h3><p class="change-source">Supplied dataset · 57 BF1 dates.</p>
<ol><li><strong>Rank observations</strong><span>Rank SWIR values to limit the influence of extremes.</span></li><li><strong>Scan possible splits</strong><span>One change vs no change; ≥8 views per side.</span></li><li><strong>Assess support</strong><span>BIC + block permutations; vary masks and features.</span></li></ol>
</div><div>"""
    + image("final/bf1_change_scan.svg", 450,
            "BF1 ranked SWIR observations, not raw proxy values; thicker 5 September candidate line and before/after fitted mean ranks")
    + """</div></div>
<div class="change-result-band"><div class="change-candidate"><span>CASE STUDY RESULT · BF1</span><strong>Candidate: early September 2023</strong><p>Best split between the 4 and 6 September views</p></div><div class="change-interpretation"><h3>Interpretation</h3><strong>Not statistically established</strong><p>ΔBIC = 9.2 · p = 0.056 / 0.122 (4 / 8-view blocks)<br>Candidate only; controls also show changes.</p></div></div>
"""
    + caption("Next: the candidate date selects BF1’s assumed load regime. Control and sensitivity diagnostics: Appendix C7.", "appendix-c-sensitivity"),
    "",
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
    "",
)

add(
    "July–December 2023: six monthly steel estimates",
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
        "appendix-d-monthly",
    ),
    "",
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
    "",
)

add(
    "Annual reporting cannot validate the H2 estimate",
    annual_reporting_chart(),
    "",
)

add(
    "Usable satellite views arrive unevenly",
    '<p class="cadence-summary"><strong>57 of 73</strong> dates usable for both furnaces · <strong>3 days</strong> median gap · <strong>10 days</strong> longest gap</p>'
    + image("final/acquisition_qa_timeline.svg", 405,
            "July to December acquisition timeline: acquired scenes, BF1 QA, BF2 QA and joint usable dates; ten-day October gap")
    + '<div class="cadence-reading"><strong>What this means for detection</strong><p>The offline scan needs ≥8 usable views on each side.<br>Eight future views took <strong>≈3.5 weeks</strong> to collect at the median.</p></div>'
    + caption("Supplied images, July–December 2023. QA = pixel quality checks. Missing views mean unknown activity. Collection time is not measured alert delay; weekly review remains a proposal.", "appendix-a-frequency"),
    "",
)

add(
    "What would tell us whether the estimates are right?",
    """
<p class="validation-lead">Three questions need independent plant records.</p>
<table class="validation-questions"><thead><tr><th>Question</th><th>Records needed</th><th>What to check</th></tr></thead><tbody>
<tr><th>Did activity really change?</th><td>Dated furnace events<br>+ periods with no event</td><td>Missed events, false alerts<br>and detection delay</td></tr>
<tr><th>Are the assumed loads realistic?</th><td>Measured furnace output,<br>scrap and yield</td><td>Compare assumed inputs<br>with plant measurements</td></tr>
<tr><th>How far are the tonnes from reality?</th><td>Independent monthly<br>crude-steel totals for this site</td><td>Compare estimated and reported<br>tonnes month by month</td></tr>
</tbody></table>
<p class="validation-bottom"><strong>Without monthly site records, the error on the 1.16 Mt scenario remains unknown.</strong></p>
"""
    + caption("Proposed checks. Calibrate on separate data, then evaluate on a reserved plant (next slide). Technical metrics and controls: speaker notes and Appendix F3.", "appendix-f-limitations"),
    "",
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
        "appendix-f-limitations",
    ),
    "",
)

add(
    "Satellite activity evidence and an auditable production scenario",
    """
<div class="conclusion-lines">
<p><span class="evidence-label measured">MEASURED</span><strong>Satellite observations</strong> · A QA-screened SWIR indicator shows BF1’s early-September decline.</p>
<p><span class="evidence-label assumed">MODELED</span><strong>Production scenario</strong> · The daily model gives <strong>≈1.16 Mt</strong> under the stated industrial assumptions; the sensitivity analysis identifies which inputs matter most.</p>
<p><span class="evidence-label inferred">NEXT TEST</span><strong>Validation</strong> · Monthly error needs site records; alerts need event and non-event labels.</p>
</div>
<blockquote class="final-insight">Heat can roughly date a furnace change. The tonnes came from assumed loads; the imagery only set the date.</blockquote>
""",
    "",
)

add(
    "",
    """
<div class="glow glow-sm"></div><div class="discussion-title">Thank you.</div>
<p class="discussion-subtitle">Questions &amp; discussion</p>
<p class="discussion-links"><a href="#appendix-index">Technical appendices A–G ↗</a><br><a href="#appendix-g-references">References ↗</a> · <a href="#appendix-f-reproduce">Reproducibility ↗</a></p>
""",
    "",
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
    "",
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
    # Final proofread: clarify inherited wording without editing archived figures.
    final_edits = {
        "appendix-c-temporal": {
            "Block permutation test: 499 draws, blocks of 4 views": "Block permutations: 499 draws; 4- and 8-view blocks",
        },
        "appendix-d": {
            "Satellite observations inform the **date**. Industrial assumptions determine the **tonnes**.": "Satellite observations inform the **candidate date**. Timing and industrial assumptions jointly determine the **tonnes**.",
        },
        "appendix-d-original-production": {
            "Split date: **−0.10 / +0.01 Mt** for the adjusted feature (4.4 kt per day); later raw-B12 dates would add up to +0.3 Mt. Versus both furnaces running all period: ≈ 0.5 Mt less. Extremes are not a confidence interval; see notes.": "Project timing profile: **1.053–1.197 Mt**, using 12 Aug–14 Sep dates (central: 1.158 Mt). At fixed loads, one day changes H2 by ≈ 4.36 kt. The separate no-BF1-reduction stress adds ≈ 0.515 Mt. Scenario extremes are not a confidence interval.",
        },
        "appendix-e": {
            "Changing the candidate date: adjusted feature 13 Aug – 7 Sep": "Retained public comparison: adjusted feature 13 Aug – 7 Sep",
        },
        "appendix-e-monthly-swir": {
            "Dashed line: imagery-only split.": "Dashed line: imagery-only **candidate** split; statistical significance is not established.",
        },
        "appendix-f": {
            "The tonnage matches because it depends only on the split date.": "The tonnage matches because both runs use the same split date and industrial assumptions.",
        },
        "appendix-g-plausibility": {
            "if the boundaries matched": "if reporting boundaries match",
            "Not used to fit the central case.": "This residual is subtraction, not reported or independently estimated H1. It cannot validate the H2 scenario.",
        },
        "appendix-g-alternatives": {
            "Rerun on the public archive; pre-registered 2022–23 backtest": "Public-archive rerun; reported 2022–23 backtest (incomplete experiment archive)",
        },
    }
    for old_text, new_text in final_edits.get(anchor, {}).items():
        assert old_text in body, (anchor, old_text)
        body = body.replace(old_text, new_text)
    if anchor == "appendix-d":
        body = """<div class="appendix-method-inputs"><div><span class="evidence-label inferred">SATELLITE INFERENCE</span><h3>Candidate change timing</h3><p>SWIR observations → rank scan<br>Candidate date, not load magnitude.</p></div><div><span class="evidence-label assumed">INDUSTRIAL ASSUMPTIONS</span><h3>Capacity and operating loads</h3><p>Furnace capacities · loads · scrap<br>Metallic yield · daily site ceiling.</p></div></div><div class="appendix-method-calculation"><h3>Daily industrial mass balance</h3><p>Candidate timing selects BF1’s assumed load regime.<br>Convert both hot-metal streams to steel; apply the daily site cap.</p></div><p class="appendix-method-output"><strong>1.16 Mt</strong> · Sum daily output over July–December 2023</p><p class="method-caption">Timing and industrial assumptions jointly determine tonnes. No monthly production labels calibrate this scenario.</p>"""
    if anchor == "appendix-f-qa":
        body = body.replace("Same code on the public Sentinel-2 archive (same site): same best split with the default mask.", "Retained public-archive observations: same default-mask candidate. Public pixel processing was not rerun here; supplied-data processing was rerun.")
    if anchor == "appendix-f-limitations":
        body = body.replace("Two or three BF–BOF sites with published output", "Separate training/test plants with monthly or finer site production; dated events and non-event labels")
    if anchor == "appendix-f-claims":
        body = body.replace("- That optical heat equals operation or throughput (M1 did not work here)", "- Industrial specificity: vegetated controls also show changes\n- That optical heat equals operation or throughput (M1 did not work here)")
    if anchor == "appendix-b-masks":
        body = body.replace("hot material is near, not on, the mapped building.", "hot material is near, not on, the mapped building. The emitting process is not identified; this is a furnace-neighbourhood indicator.")
    if anchor == "appendix-g-plausibility":
        body = re.sub(r"Same central loads, BF1 alone Jan–Mar, both Apr–Jun:.*?cannot validate the H2 scenario\.", "Annual minus modeled H2 gives a residual, not an independent H1 estimate. Any H2 can reconcile by changing that residual. Earlier H1 load/restart extrapolations were assumption-only, with no satellite H1 estimate. As on slide 12, this cannot validate H2.", body, flags=re.S)
    if anchor == "appendix-g":
        body = body.replace('<img src="figures/fig_annual.svg"', '<p class="source-status-warning">2021 · GEM-only value · UNVERIFIED</p>\n<img src="figures/fig_annual.svg"').replace("max-height:470px", "max-height:410px")
    if anchor == "appendix-g-alternatives":
        body = body.replace("VIIRS Nightfire and ECOSTRESS for night-time heat", "VIIRS Nightfire / ECOSTRESS: night-time heat; separate-furnace resolution not established")
    appendix(f"{prefix} · {heading}", body + extra, notes, anchor)


reuse(
    32,
    "A1",
    "appendix-a",
    "",
)
reuse(
    33,
    "A2",
    "appendix-a-acquisitions",
    "",
)
reuse(
    34,
    "A3",
    "appendix-a-coverage",
    "",
)
appendix(
    "A4 · Acquisition QA and offline collection time",
    image("final/acquisition_qa_timeline.svg", 430,
          "Complete supplied-image acquisition QA timeline with all 73 acquisitions, per-furnace acceptance and the longest gap")
    + '<div class="qa-appendix-facts"><p><strong>Supplied collection</strong><br>57/73 joint usable · gap median 3.007 d<br>90th percentile 5.000 d · maximum 10.001 d</p><p><strong>Eight future usable views</strong><br>24.4 d median collection time at eligible starts<br>Not a measured alert delay</p></div>'
    + caption("14 cloud-related rejected dates; 2 other QA/missing. Public rerun: 50 joint usable dates. Reported historical backtest: gaps up to 22 days. Missing views remain unknown."),
    "",
    "appendix-a-frequency",
)

reuse(
    29,
    "B1",
    "appendix-b",
    "",
)
reuse(
    30,
    "B2",
    "appendix-b-masks",
    "",
)
reuse(
    6,
    "B3",
    "appendix-b-extraction",
    "",
)

reuse(
    22,
    "C1",
    "appendix-c",
    "",
)
reuse(
    10,
    "C2",
    "appendix-c-original-series",
    "",
)
reuse(
    11,
    "C3",
    "appendix-c-statistics",
    "",
)
reuse(
    7,
    "C4",
    "appendix-c-rank-scan",
    "",
)
reuse(
    31,
    "C5",
    "appendix-c-temporal",
    "",
)
reuse(
    24,
    "C6",
    "appendix-c-backtest",
    "",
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

Vegetated public-rerun controls also change: ΔBIC 20.8 / 28.3; four-view p = 0.002 / 0.012. These tests detect temporal shifts, not their industrial cause. Smaller control amplitudes do not establish specificity or a calibrated false-alarm rate.
"""
    + '<div class="change-secondary"><div>'
    + image("final/hot_pixel_contrast.svg", 270, "Retained public-rerun before/after hot-pixel frequencies for BF1 and BF2")
    + '</div><div><h3>Public rerun · separate diagnostic</h3>'
    + controls_table()
    + '<p>BF1 p = 0.274 with 8-view blocks (retained result; experiment table absent). Each control has its own best split date.</p></div></div>',
    "",
    "appendix-c-sensitivity",
)

reuse(
    5,
    "D1",
    "appendix-d",
    "",
)
reuse(
    8,
    "D2",
    "appendix-d-daily",
    "",
)
reuse(
    9,
    "D3",
    "appendix-d-monthly",
    "",
)
reuse(
    12,
    "D4",
    "appendix-d-original-production",
    "",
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

<div class="assumption-provenance"><p><strong>A01–A02 · Capacities:</strong> BF1 2.0 Mt/year is an analyst approximation. S&amp;P [4] reports a 2 Mt/year BF; treating this as BF2 hot metal is conditional. EUROMETAL [9] gives aggregate context, not equal furnace ratings.</p><p><strong>A03–A07 · Loads, scrap and yield:</strong> analyst scenarios; no plant measurements or SWIR calibration. The scrap factsheet [10] gives route context, not Fos-specific percentages.</p></div>
Exact 2023 unit ratings remain unverified. Assumption IDs and bounds: `metadata/assumptions.yaml`.
""",
    "",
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
    "",
    "appendix-d-ceiling",
)

reuse(
    13,
    "E1",
    "appendix-e",
    "",
)
reuse(
    37,
    "E2",
    "appendix-e-models",
    "",
)
appendix(
    "E3 · Production totals by model",
    image("fig_models.svg", 480, "Original M0, M1 and M1_split H2 model-total comparison")
    + caption(
        "Dots: central scenarios. Horizontal segments: modeled low–high scenario totals, not confidence intervals. Model differences do not measure prediction error."
    ),
    "",
    "appendix-e-original-totals",
)
reuse(
    36,
    "E4",
    "appendix-e-monthly-swir",
    "",
)

with (HERE / "data/final/one_at_a_time_sensitivity.csv").open() as f:
    sensitivities = list(csv.DictReader(f))
input_labels = {
    "bf2_utilization": "BF2 load",
    "scrap_fraction_of_metallic_charge": "Scrap share of metallic charge",
    "bf2_hot_metal_capacity_tpy": "BF2 hot-metal capacity (t/year)",
    "candidate_split_date": "Candidate split date",
    "bf1_utilization_before": "BF1 active load",
    "bf1_hot_metal_capacity_tpy": "BF1 hot-metal capacity (t/year)",
    "bf1_utilization_after": "BF1 residual load",
    "metallic_to_crude_yield": "Metallic yield",
    "steelshop_availability": "Steelshop availability",
    "steelshop_crude_capacity_tpy": "Site steel ceiling (t/year)",
}


def format_sensitivity_input(parameter, value):
    if parameter == "candidate_split_date":
        return value
    if parameter.endswith("_tpy"):
        return f"{float(value):,.0f}"
    return f"{float(value):.0%}"


for k, subset in enumerate([sensitivities[:5], sensitivities[5:]]):
    rows = [
        "| Input varied | Low input | High input | H2 at low / high input (Mt) |",
        "|---|---:|---:|---:|",
    ]
    for r in subset:
        rows.append(
            f"| {input_labels[r['parameter']]} | {format_sensitivity_input(r['parameter'], r['low_input'])} | {format_sensitivity_input(r['parameter'], r['high_input'])} | {float(r['output_at_low_tonnes']) / 1e6:.3f} / {float(r['output_at_high_tonnes']) / 1e6:.3f} |"
        )
    appendix(
        f"E{5 + k} · One-at-a-time endpoints ({k + 1}/2)",
        "\n".join(rows)
        + "\n\nAll other inputs remain central. Central H2 = 1.157632 Mt. Timing endpoints are an exploratory profile; no probability distribution is assigned.",
        "",
        f"appendix-e-oat-{k + 1}",
    )

appendix(
    "E7 · Sensitivity to all ten tested inputs",
    image("final/sensitivity_tornado.svg", 560,
          "Complete ten-factor one-at-a-time tornado retained with low/high industrial inputs and timing profile")
    + caption("All other inputs fixed at central values. Scenario spans have no assigned probability. Timing bounds are exploratory, not a confidence interval."),
    "",
    "appendix-e-tornado",
)

reuse(
    35,
    "F1",
    "appendix-f",
    "",
    '\n<div class="evidence-caption">Audit status: project pipeline reproduced; public pixel processing not rerun. Public 8-block p = 0.274 is retained; its source experiment table is absent.</div>\n',
)
reuse(
    23,
    "F2",
    "appendix-f-qa",
    "",
)
reuse(
    16,
    "F3",
    "appendix-f-limitations",
    "",
)
reuse(
    39,
    "F4",
    "appendix-f-claims",
    "",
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
    "",
    "appendix-f-reproduce",
)

reuse(
    27,
    "G1",
    "appendix-g",
    "",
)
reuse(
    28,
    "G2",
    "appendix-g-events",
    "",
)
reuse(
    38,
    "G3",
    "appendix-g-plausibility",
    "",
)
reuse(
    25,
    "G4",
    "appendix-g-alternatives",
    "",
)
appendix(
    "G5 · Regional context",
    image("map_region.jpg", 510, "Original Gulf of Fos regional Sentinel-2 true-colour map")
    + caption("Public Sentinel-2 L2A imagery; Natural Earth [8]."),
    "",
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
    "",
    "appendix-g-site",
)
appendix(
    "G7 · Facility and control geometry",
    image("fig_site.svg", 480, "Original projected facility and control geometry plot")
    + caption(
        "Facility and control outlines: metadata/facilities.geojson; dated OSM provenance [2]."
    ),
    "",
    "appendix-g-geometry",
)

refs = """
1. [ArcelorMittal, 2023 Annual Report](https://www.sec.gov/Archives/edgar/data/1243429/000124342924000005/mt-20231231.htm) — annual table p. 95; site scope pp. 97–98 (printed pagination).
2. [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL — dated geometry and names.
3. [SteelOrbis, 13 October 2023](https://www.steelorbis.com/steel-news/latest-news/arcelormittal-mediterranees-bf-no-1-to-remain-shut-due-to-lower-demand-1310201.htm) — reported BF1 event context.
4. [S&P Global, 13 March 2023](https://www.spglobal.com/energy/en/news-research/blog/metals/031323-back-in-action-european-mills-restart-idled-blast-furnaces-on-higher-flat-steel-prices) — BF2 restart/capacity context; capacity unit basis unclear.
5. [Company industrial dossier, 2025](https://france.arcelormittal.com/IMG/pdf/debatfbp-arcelormittal-dmo.pdf), pp. 6, 14 — later site-capacity reference.
6. [Global Energy Monitor, Fos plant registry](https://www.gem.wiki/ArcelorMittal_M%C3%A9diterran%C3%A9e_-_Fos_sur_Mer_steel_plant) — contextual inventory; 2021 output unverified.
7. [TransitionZero, The Spotlight Effect, 2021](https://blog.transitionzero.org/hubfs/Analysis/The%2BSpotlight%2BEffect.pdf) — prior monitoring work.
8. [Copernicus Sentinel-2 products](https://sentiwiki.copernicus.eu/web/s2-products); [Natural Earth](https://www.naturalearthdata.com/) — sensor and locator context.
9. [EUROMETAL, February 2023](https://eurometal.net/steelmaker-arcelormittal-france-plans-to-restart-fos-sur-mer-blast-furnace-in-april/) — aggregate BF capacity context.
10. [World Steel Association, scrap factsheet, 2021](https://worldsteel.org/wp-content/uploads/Fact-sheet-on-scrap_2021.pdf) — route context, not measured Fos inputs.
"""
appendix(
    "G8 · References and dated source records",
    refs
    + "\nSource URLs, dates and boundary notes: `metadata/sources.csv`; supporting documents: `docs/`.\n\nAnnual-report tables (2022–2024): `data/annual_reporting_context.json` — direct URLs and page locators.",
    "",
    "appendix-g-references",
)

from speaker_notes import apply_speaker_notes

pages = apply_speaker_notes(pages, HERE)
text = header + "\n" + "\n".join(pages)
(HERE / "slides.qmd").write_text(text, encoding="utf-8")
print(f"Assembled 17 main slides + {len(pages) - 17} appendix slides.")
