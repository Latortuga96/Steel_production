# Scientific QA and limits

## V9 audit follow-up — 4 November 2026

Corrected dataset provenance, retained/rerun status, three PDF destinations, H1 subtraction wording, capacity-assumption context, control specificity limits and direct source links. Harmonized D1 with the two-input mass balance; flagged the unverified 2021 value and clarified scenario segments and proposed thermal-sensor resolution. Notes and generated deliverables updated. Scope, page-by-page changes and verification limits: `AUDIT_V9_CORRECTIONS.md`. Earlier entries below describe preceding revisions.

Current scope correction — 4 November 2026: Slide 12 now separates the reported 2023 annual total (2.40 Mt), H1 not independently estimated, and the unchanged H2 conditional scenario (1.16 Mt). The assumed 2.394 Mt annual extension has been withdrawn from the main presentation and active build. Annual reporting cannot validate H2 without independent H1 information and matching industrial boundaries. Notes and audits follow this scope. See `ANNUAL_COMPARISON.md`.

The deck reports an auditable conditional production scenario, not validated monthly output. This review separates numerical correctness, reproducibility, physical interpretation and industrial accuracy.

## Numerical evidence

| Check | Evidence and result |
|---|---|
| Full supplied-data pipeline | 949 raster files, 73 acquisitions; 45 tests passed, no failures/errors/skips. Deprecation warnings in existing geospatial code remain non-fatal. |
| Clean source-copy reproduction | Started without outputs, verified import from copied source; 11 tables match at rtol/atol 1e-12. `review/clean_reproduction.json` records source hashes and scope. This uses the same dependency environment, not an independent software implementation. |
| Daily accounting | 184 daily rows; BF1 + BF2 steel equivalents sum to capped site production. Daily sums reconcile with the authoritative engineering model and all six monthly totals at rtol 1e-12, atol 1e-7 t. |
| Central scenario | 1,157,631.587 t; BF1 contribution 321,402.740 t and BF2 836,228.848 t. These are downstream steel-equivalent accounting attributions under common scrap/yield. |
| Monthly central totals | 281,772.764; 281,772.764; 159,247.059; 146,521.837; 141,795.326; 146,521.837 t. Rounded presentation values: 282/282/159/147/142/147 kt. |
| Site cap | Central daily ceiling 9,863.014 t/day; no central day binds. Separate low-availability test checks a binding ceiling before monthly aggregation; proportional attribution preserves totals. |
| Tornado | Nine industrial inputs use low/base/high values from `metadata/assumptions.yaml`, one at a time. A tenth row varies only the split between project profile endpoints 12 Aug and 14 Sep. All 20 endpoints independently recomputed against `engineering_months`. No probability distribution or CI assigned. |
| Tornado interpretation | BF2 load is largest within this documented OAT comparison (0.935–1.316 Mt). Timing gives 1.053–1.197 Mt for the chosen profile. A no-reduction structural stress is separate and can be larger; load dominance is not claimed over every possible scenario. |
| Project change | BF1: 5 Sep, medians 0.054716665 → 0.012699994; ΔBIC 9.232802; four/eight-view p .056/.122. Frozen change and temporal-check files retain exact values. |
| Public hot-pixel comparison | Recounted committed observations: BF1 11/22 → 2/29; BF2 14/22 → 16/28. Same-data split selection is explicit. |
| Coverage | 57 jointly usable of 73 supplied acquisitions; monthly 13/10/10/9/7/8. Gap median 3.007 d, p90 5.000 d, max 10.001 d. 14 joint rejections are cloud-related and two other QA/missing. |
| Annual-fit exercise | Existing separate script rerun: H2 1.072–1.367 Mt, common fitted load .704–.844. It uses annual/event assumptions and is not calibration of the primary scenario or independent validation. |
| Deterministic charts | Two consecutive builds from identical inputs produce byte-identical seven SVGs and seven PNGs; hashes recorded in `review/chart_determinism.json`. |

## Run identity and retained evidence

- **Fresh supplied-image results:** project observations, masks, QA, feature/mask sensitivity, temporal checks, engineering scenarios and numerical accounting were rerun. Frozen tables and hashes are in `data/final/`.
- **Public rerun:** committed observations/summary are retained. Medians and hot-pixel counts were recomputed from those tables; public raw-pixel processing was not rerun. The main scatter uses BF1 n=51, BF2 n=50, with 50 joint dates. Supplied BF1/BF2 counts are 57/58, with 57 joint dates. These samples are not pooled.
- **Public eight-block p=.274:** retained from the prior presentation's reprocessing table; the source experiment output is absent. Public four-block p=.038 is in the committed summary. Both are disclosed together.
- **Public buffer/full-feature sensitivity:** original range figure and prior comparison are preserved. Full public sensitivity experiment tables are not archived, so the 1.06–1.45 Mt all-feature range and public buffer dates are not independently regenerated. They are distinct from the new project-profile OAT timing row.
- **Historical BF2 backtest:** reported December decline (14 Dec, ΔBIC21, p.014) and April restart (5 Apr, ΔBIC5.6, p.19) are retained. Detailed W1/W2 outputs and complete historical inputs are unavailable. Known-month windows constrain dates. Controls flag 3/4 vegetated tests, 3/8 across all non-event controls. Neither blind event validation nor tonnage validation is claimed.
- **Annual/historical context:** 2.4 Mt is a reported 2023 Méditerranée unit total. Matching the model's site boundary is unproven. The 4 Mt/year reference is documented in 2025, not a verified exact 2023 steelshop rating. Earlier annual bars remain original context; the 2021 GEM-only value remains explicitly unverified.

## Four-perspective critical review

This is a review using four disciplinary lenses, not a claim that four independent people reviewed the deck.

| Perspective | Finding and resolution |
|---|---|
| Geospatial science | Kept L2A reflectance/possible-emission caveat; no temperature or throughput calibration. New masks use actual extraction-grid QA; map labels use projected OSM footprints and metric scales. Clarified 40/43 supplied-grid versus 44/46 public-grid pixels. |
| Industrial process | Made capacity/load/scrap/yield assumptions prominent. Explained metallic charge, combined-furnace site capping, residual-load allowance and steel-equivalent attribution. No claim that each furnace separately makes crude steel. |
| Statistics | Kept marginal primary p-values, public block-length reversal, selected-split dependence, seasonal controls, feature/mask sensitivity and missing experiment tables visible. Separated scenario extremes, profile timing, all-feature ranges and annual fitting. |
| Presentation design | Satellite evidence appears on slides 3–5. Main narrative has 17 slides with one main message each; repeated workflows moved to appendix. Enlarged charts, repaired SVG font fallback/index layout, retained the October exception, and linked technical detail. |

## Render and delivery checks

The complete 57-page PDF and all page PNGs at 1600 × 900 were visually reviewed, along with seven new plot PNGs and the native mass-balance slide. Contact sheets cover all pages and a dedicated sheet covers the 17 main slides. Layout checks report no missing images, broken internal slide links, browser errors, off-page text or element overflow. Internal named PDF destinations resolve from the discussion slide to the index, references and reproducibility pages. Automated checks complement visual inspection; they cannot establish scientific validity.

The 21 original figure files are unchanged by SHA-256 and every one appears in the final deck. All eight bibliography entries and original supporting materials remain accessible. `FIGURE_INVENTORY.md` identifies exact generators, inputs, run status and PDF page locations. The archive preserves the prior 39-slide source and historical notes; these archived materials are not the live English deck.

After the editorial pass, the PDF and all contact sheets were rebuilt. Slides 2, 7, 10, 12 and 14 were inspected at full resolution for the five feedback corrections. The new control table reads BF1/W/E statistics from the committed public summary; control proxy changes remain below 0.010 versus about 0.083 at BF1. Labels on the first three sensitivity spans use recomputed model endpoints. Repeated chart builds remain byte-identical. No scenario inputs, production calculations or original figures changed during this pass.

## Remaining scientific limitations

No monthly site ground truth, verified absolute utilization, fully established 2023 furnace-capacity basis or calibrated SWIR-to-production mapping is available. Solar reflection, thermal contamination, atmospheric processing, seasonality, 20 m mixing, clouds and hot-material handling can affect the proxy. The false-alarm rate, exact shutdown day and operational alert latency remain unknown. A median 24.4-day collection time for eight views is not an alert-delay measurement. Cross-site transfer and EAF/DRI extensions remain proposals requiring calibration and held-out validation.

## Methodology overview restored

Inserted a native HTML/CSS workflow as main slide 6, between the observation series and the detailed extraction. The three evidence levels lead to the unchanged 1.16 Mt conditional scenario. The deck now has 17 main slides and 40 appendices. Speaker notes, oral timing and main-slide references were renumbered. No scientific inputs or model outputs changed. The existing D1 overview remains in the appendix.

## Two-branch methodology refinement

Replaced only main slide 6 with separate observational/inference and industrial-assumption branches converging into the daily mass balance. The date selects the assumed BF1 load regime; it does not predict load magnitude. The slide labels the output as modeled and conditional and names monthly aggregation. No model inputs, calculations, totals or other slide bodies changed. The 57-page PDF and slide-6 preview were rebuilt and inspected; the existing appendix D1 remains intact.

## Slide 6 design and writing pass

Recomposed the workflow as two input blocks on the left, an explicit daily calculation in the centre and the conditional total on the right. Blue marks observations, purple the inferred date, orange the assumptions. Orthogonal vector connectors merge the two inputs. The central model shows load-regime selection, conversion and daily site capping; monthly aggregation connects it to the unchanged 1.16 Mt total.

Applied the no-ai-slop skill to the slide and its speaker notes: shortened the title, removed the repeated closing summary, used concrete process verbs and retained the specific scientific qualifications. The scientific-writing skill was not found among available or local skills; a direct scientific review checked product level, candidate-date uncertainty, assumed loads, conversion order, aggregation and the absence of monthly ground truth. No new findings, inputs or calculations were introduced. The complete edited slide is in slides.qmd and its preview is review/slides/slide-06.png.

Writing checks passed: preserved meaning and numbers; no promotional claims, filler, invented calibration or probability interpretation. Notes match the new spatial order. Only slide 6 was redesigned; appendix D1 and other slides remain unchanged.

## Slide 4 spectral legend

Verified make_maps.py / chips(): RGB maps to B12, B11, B8A on the 20 m B12 grid, with fixed channel display scales 0.55/0.45/0.40 and clipping to [0,1]. Added a visible legend and speaker clarification; original chips_bf.jpg is unchanged. The composite is not a difference map. The modeled indicator is the mean of the three highest target B12−B11 values minus the background-ring median difference; it is an exploratory spectral contrast without temperature or utilization calibration.

## Closing narrative, slides 11–16

Reworded six titles to foreground the tested sensitivity, annual context, observed cadence, validation priorities, second-plant experiment and delivered contributions. The conclusion now leads with the extracted indicator and auditable conditional scenario. Retained the uncertainty qualifications, monthly-ground-truth requirement and event/non-event validation need. Updated speaker transitions and oral rehearsal. Figures, source data, assumptions and calculations are unchanged. Wording avoids claims of quantified predictive uncertainty, proven scaling or validated event detection.

## Full-deck no-ai-slop verification

Reviewed the live text and all 57 rendered pages after editing 41 titles and selected body copy. Figure references and explicit appendix anchors match the previous source; original figure hashes, daily accounting and sensitivity audits pass. Statistical significance remains explicitly unestablished on slide 8, and the conditional production and missing-ground-truth qualifications remain visible. No model inputs, data files or figure generators changed. Layout checks report 57 pages, 17 main slides, no overflow or broken links. EDITORIAL_REVIEW.md lists all title edits and the user-directed exception for the closing quotation.

## Slide 8 input-to-result explanation

Rebuilt slide 8 around the actual date-inference question: one SWIR value per usable date from slide 7, rank the contrasts, compare admissible splits and carry the candidate into the assumed-load model. Added a deterministic supplied-run BF1 rank-series plot from 57 frozen observations; dots are ranks and the horizontal segments are fitted mean ranks. The existing 5 September candidate and statistical results are unchanged. The public hot-pixel chart and control comparison moved to appendix C7, with their run identity and limitations preserved. Main slide 8 now uses only supplied-run observations. Updated oral notes and figure inventory; the complete deck remains 17 main + 40 appendix pages. The build now creates eight figures rather than seven.

## Terminology and slide 15 workflow

Replaced the requested English term in live slide prose and notes with specific references to observations, source records or cross-site evaluation. Internal CSS class names remain implementation details. Replaced slide 15’s six-step zigzag with three left-to-right phases: prepare site data, calibrate on training plants, then evaluate the reserved test plant. Each phase names its output. The slide marks this as a proposed protocol and reserves the test plant before calibration. Existing numerical results and scientific qualifications are unchanged.

## Slide 15 data-flow redesign

Replaced the three text columns with an editable diagram: site inputs split into training and reserved-test branches, training produces frozen settings, and both branches enter held-out evaluation. Orthogonal vector arrows terminate at their destination blocks. The slide explicitly describes a proposed protocol; none of its performance metrics are presented as measured results from this project. Updated presenter notes and oral script.

## V8 review clarifications

Slide 8 now names the rank/57 scale change and displays the unvalidated-detector qualification prominently. Slide 15 states that independent monthly production records are required and currently unavailable, with event/non-event evaluation as the fallback without them. Notes and defense material identify records to seek and describe training-only calibration in a repeated leave-one-plant-out experiment. No new analysis, result, figure or dataset was introduced.

## Slide 8 projection readability

Targeted hierarchy change only: short scan explanation at left, larger rank-series plot at right, prominent candidate-date panel and compact interpretation panel below. The plot labels normalized ranks versus raw proxy and uses thicker candidate/mean lines. Statistical values, candidate date, frozen observations and inference are unchanged. Diagnostics remain in appendix C7; no new figure or analysis was added.

## Slide 8 method before case result

Changed the headline to the general activity-change method and replaced date selection as step three with statistical support checks: BIC against no change, block permutations and mask/feature sensitivity. BF1 is labeled as a case-study output in early September; the 4–6 September acquisition bracket is retained, while the 5 September annotation remains on the unchanged chart as its representative midpoint. Reduced the result-panel typography and updated oral notes. The ranks, dates, statistics and production scenarios are unchanged. No blind-validation claim is introduced.

## Slide 9 two-regime explanation

Replaced the per-furnace formula chain with two explicit site configurations: BF1/BF2 at 75%/75%, then 3%/75%, yielding the unchanged 9,089 and 4,727 modeled t/day. The candidate-derived switch is shown above, while shared capacity/scrap/yield/site-ceiling assumptions appear below. The capacity basis is unverified, loads are not SWIR estimates, and the residual is a convention. A secondary site-level equation explains the calculation; the detailed per-furnace conversion remains in D2. No data, assumptions or model results changed.

## Slides 10–11 reading aids

Slide 10 now links explicitly to the daily loads on slide 9, annotates September’s 4 before/26 after days on its bar, and explains BF2’s month-length variation. Removed the misleading split line between monthly bars. Slide 11 starts with the BF2 low/central/high load example and shows the five largest OAT spans with their production endpoints and central line. The complete ten-factor chart is retained on new appendix E7, alongside existing endpoint tables E5/E6. The deck is now 58 pages: 17 main + 41 appendix. Nine deterministic plots are generated. Numerical inputs, all ten sensitivity rows, monthly totals and the 1.16 Mt scenario are unchanged.

## Slides 12–14 validation and monitoring sequence

Slide 12 distinguishes the annual reported figure and six-month modeled scenario; the 1.24 Mt residual is secondary conditional arithmetic, not an independent estimate. Slide 13 foregrounds 57/73 usable dates, three-day median and ten-day maximum gaps, separately from the current offline detector’s eight-view rule and unmeasured alert delay. The complete QA timeline moved to appendix A4, retaining its detailed counts and reported-history caveats. Slide 14 connects three tests directly to the observed activity candidate, assumed industrial mapping and conditional tonnage, then leads into the reserved-plant protocol. Updated oral transitions. The deck remains 58 pages (17 main + 41 appendix), with unchanged scientific data, calculations and figures.
