# Final presentation changes

## V9 audit follow-up — 4 November 2026

Corrected dataset provenance, retained/rerun status, three PDF destinations, H1 subtraction wording, capacity-assumption context, control specificity limits and direct source links. Harmonized D1 with the two-input mass balance; flagged the unverified 2021 value and clarified scenario segments and proposed thermal-sensor resolution. Notes and generated deliverables updated. Scope, page-by-page changes and verification limits: `AUDIT_V9_CORRECTIONS.md`. Earlier entries below describe preceding revisions.

## Slide 12 calendar redesign — 4 November 2026

Replaced the full-width navy banner and pale cards with an editorial two-column composition. The reported annual total sits separately at left; equal-width calendar halves at right show missing H1 in neutral grey and conditional H2 in deep petrol blue. A terracotta conclusion identifies the missing independent H1 information. Calendar widths encode time, not tonnes. Shortened visible text and updated pointing cues; scientific quantities and scope are unchanged. PDF/HTML regenerated, slide visually inspected, notes and scientific audits passed, and contrast checked under both system colour preferences in Chromium. No new slide-12 overlap or overflow was detected.

## Withdraw unsupported annual comparison — 4 November 2026

Slide 12 now separates the reported 2023 annual total (2.40 Mt), H1 not independently estimated, and the unchanged H2 conditional scenario (1.16 Mt). The assumed 2.394 Mt annual extension has been withdrawn from the main presentation and active build. Annual reporting cannot validate H2 without independent H1 information and matching industrial boundaries. Notes and audits follow this scope. See `ANNUAL_COMPARISON.md`.

The main slide uses a navy reported-total block, a neutral unknown-H1 panel and a blue conditional-H2 panel. No annual prediction bar or subtraction is shown. Earlier entries below record superseded revisions.

## Copy cleanup and consistent panel colours — 4 November 2026

Simplified the annual comparison's title, heading, labels and caveat with the no-ai-slop skill. Replaced the single grey annual-calculation strip with separate assumption, original-model and total panels. Shared pale-blue/peach/violet colour variables now apply to the methodology, regimes, candidate and transfer panels. Declared light colour-scheme and exact print colours, and kept the Mt axis unit unbroken. HTML/PDF regenerated and Chromium light/dark-preference contrasts checked; native Firefox inspection remains unavailable through the current computer-use tool.

## Full-year comparison replaces the main residual — 4 November 2026

At the user's request, slide 12 now compares reported full-year 2023 output (2.40 Mt) with a newly calculated annual scenario (2.394 Mt). H1 is calculated from assumed BF1 load and BF2 restart timing, then added to unchanged original H2; it is not annual-minus-H2. Displayed assumptions and the 2.26–2.39 Mt April restart-date sensitivity distinguish this post-hoc engineering extension from the original six-month satellite model and from annual-constrained fitting. Slide 10 explicitly names six monthly estimates; the old subtraction remains a separate appendix diagnostic. Details and verification: `ANNUAL_COMPARISON.md`. Notes, rehearsal text and figure inventory updated.

## Final slide-by-slide proofread — 4 November 2026

Inspected all 58 pages individually at 1600×900, then re-inspected affected pages after corrections. Adjusted the slide 6 aggregation label, slide 15 input-box padding, the closing sentence, and spacing below large appendix values. Sensitivity tables now use readable labels, percentages and grouped capacity values. Clarified the candidate status in E4, the current project timing profile in D4, retained public sensitivity in E1, the common date/assumptions in F1, and the unmeasured H1 residual in G3. Removed the unsupported preregistration wording and added the 2022–2024 report-source record to the references. Model inputs and outputs are unchanged.

Full checklist: `FINAL_PROOFREAD.md`. Automated layout, image/link, note consistency and scientific accounting checks pass. DOM intersection report: `review/overlap_qa.json`; its sole remaining candidate is the cover title’s font boxes, visually checked with no glyph collision. This proofread does not rerun or newly claim the existing 45 software tests and 11-table reproduction.

## Slide 12 annual-report chart — 4 November 2026

Follow-up clarity pass: every annual bar now says “reported”; the orange segment says “model estimate”, the hatching says “calculated residual”, and a separate label explicitly states that reported July–December output is unavailable. The conclusion therefore states that prediction error cannot be calculated from this comparison. Notes use the same distinctions.

Replaced the number-only annual comparison with three zero-based reported bars: 3.10 Mt in 2022, 2.40 Mt in 2023 and 1.90 Mt in 2024 for the Méditerranée reporting unit. Primary company-authored SEC tables for 2022/2023 and the company 2024 PDF were inspected; direct links and locators are recorded in `data/annual_reporting_context.json`.

A separate 2023 bar uses the same Mt scale and origin. Its orange H2 segment comes from the unchanged precise model total; its hatched H1 segment is the conditional annual-minus-model residual. Labels distinguish reported, modeled and calculated quantities. Matching site/reporting boundaries remain a condition, 2024 is later context, and monthly accuracy remains unknown. Updated slide 12 notes, rehearsal script, appendix backup, figure inventory and numerical/layout checks. No production assumptions or model outputs changed.

## Speaker-note review and restored acquisition calendar — 4 November 2026

Read all 58 speaker-note blocks against the current deck and rewrote all 17 main speeches, separating delivery, pointing cues, optional answers and transitions. A single JSON source now generates the integrated notes, both Markdown note files and rehearsal script, with a consistent suggested 18:55 allocation (not measured delivery time). Corrected obsolete transitions, the sensitivity example, supplied/public-run distinctions and exact scenario day counts. Review details: `SPEAKER_NOTES_REVIEW.md`.

Restored the acquisition QA calendar to main slide 13 at the user's request. It retains the distinction between usable gaps, collection time and unmeasured alert delay. Slide 14 now reads across three concrete questions, required plant records and checks; technical metrics remain in the notes. Only those two visible slide bodies changed. Re-rendered all 58 pages, inspected the changed slides, and checked note consistency, deterministic assembly and the presentation audit. No scientific inputs or production calculations changed.

## Copy edit and final feedback

Applied the no-ai-slop skill to slide copy, speaker notes and interview answers. Shortened abstract titles, cut filler and repeated production notes, and kept the user-requested closing sentence and scientific caveats. Separated the study window from dated events on slide 2; added numerical control comparisons to slide 7; labeled the first three tornado spans on slide 10; enlarged slide 12's markers; and made slide 14 a numbered workflow. Added an English rehearsal script with a 17-minute schedule. See EDITORIAL_REVIEW.md and ORAL_SCRIPT.md.

- Replaced the 19-slide main sequence with a 16-slide investigation: industrial need → imagery → activity decline → inference → conditional tonnes → sensitivity → limits → monitoring → transfer.
- Moved the original eight-date SWIR sequence to slide 4. Added a supplied-data true-colour/SWIR site view and a shared-scale BF1/BF2 scatter plot with medians, context month, gaps and the October exception.
- Replaced repeated main-slide workflows with real extraction masks and a native, editable daily mass-balance diagram. Kept detailed workflows in the appendix.
- Added hot-pixel comparison bars with observed denominators, daily-model furnace contribution bars, a documented one-at-a-time sensitivity chart and an acquisition/QA timeline.
- Distinguished project versus public runs, measured radiometry versus assumed tonnage, reported annual totals versus inferred subtraction, and observation cadence versus alert latency.
- Organized 40 supporting slides into appendices A–G with links. All 21 original figure files remain byte-for-byte unchanged and appear in the live deck. The previous 39-slide source and notes are archived.
- Reintroduced the requested dark navy editorial cover with orange glow while retaining the real supplied Sentinel-2 background requested in the latest feedback. Discussion uses the matching dark treatment.
- Rewrote final speaker notes and 27 interview answers in English. Preserved all eight bibliography entries and dated metadata references.
- Added deterministic chart generation, frozen derived inputs, daily contribution/sensitivity tables, a numerical audit, full-resolution page renders, contact sheets and a reusable layout checker.
- Added four scenario-accounting checks to the existing 41 tests. The daily accounting is checked both with and without a binding site ceiling; every tornado endpoint is independently recomputed against the authoritative engineering model.

## Clarifications found during review

- The supplied reference grid gives 40/43 target pixels; the retained original public-grid mask figure gives 44/46. Both are labeled by run; the display projection is not substituted for the extraction grid.
- The new timing row uses the project's exploratory 12 Aug–14 Sep profile. It does not silently replace the retained 1.06–1.45 Mt all-feature range, and it does not mix a no-reduction stress into date-only uncertainty.
- BF2 has 58 individually usable supplied observations, while only 57 dates pass for both furnaces. Updated the old “50–57 per furnace” wording to “50–58.”
- Clarified historical control counts as 3/4 vegetated tests, 3/8 across all non-event controls; removed an overbroad claim that reported dates were excluded from *all* fitting. They are excluded from the primary imagery-only fit, whereas historical windows and the optional annual-fit exercise use event context.
- Replaced “summer gap” with “July–December gap”: the observed ten-day maximum occurs in October.
- Corrected browser SVG font fallback and the appendix-index layout after inspecting the rendered slides. No scientific values were altered to improve visual agreement.

## Restore the methodology overview

Added main slide 6, “From Satellite Observations to Steel Production Scenarios”, after the complete time series. It connects measured satellite observations, inferred temporal change and assumed industrial mass balance to the 1.16 Mt conditional scenario. Existing slide content and the D1 appendix overview are retained. Main-slide numbering, notes, oral timing, inventories and review artifacts now follow the 17 + 40 structure.

## Two-branch methodology refinement

Replaced only main slide 6 with separate observational/inference and industrial-assumption branches converging into the daily mass balance. The date selects the assumed BF1 load regime; it does not predict load magnitude. The slide labels the output as modeled and conditional and names monthly aggregation. No model inputs, calculations, totals or other slide bodies changed. The 57-page PDF and slide-6 preview were rebuilt and inspected; the existing appendix D1 remains intact.

## Slide 6 design and writing pass

Recomposed the workflow as two input blocks on the left, an explicit daily calculation in the centre and the conditional total on the right. Blue marks observations, purple the inferred date, orange the assumptions. Orthogonal vector connectors merge the two inputs. The central model shows load-regime selection, conversion and daily site capping; monthly aggregation connects it to the unchanged 1.16 Mt total.

Applied the no-ai-slop skill to the slide and its speaker notes: shortened the title, removed the repeated closing summary, used concrete process verbs and retained the specific scientific qualifications. The scientific-writing skill was not found among available or local skills; a direct scientific review checked product level, candidate-date uncertainty, assumed loads, conversion order, aggregation and the absence of monthly ground truth. No new findings, inputs or calculations were introduced. The complete edited slide is in slides.qmd and its preview is review/slides/slide-06.png.

Writing checks passed: preserved meaning and numbers; no promotional claims, filler, invented calibration or probability interpretation. Notes match the new spatial order. Only slide 6 was redesigned; appendix D1 and other slides remain unchanged.

## Final slide 6 polish

Increased the monthly-aggregation label contrast and size, kept 1.16 Mt on one line and clarified the inferred output as “BF1 candidate date”. Layout and vector connectors remain unchanged. Other slide sources and PDF page rasterizations are identical to the preceding version.

## Why SWIR inset on slide 3

Added a short observational motivation beneath the true-colour/SWIR comparison. The inset pairs the possible visibility of very hot materials with reflected-sunlight and surface-property effects. Speaker notes distinguish this from direct temperature, operation or throughput measurement. Reduced only the display height of the unchanged site image to preserve spacing.

## Closing narrative, slides 11–16

Reworded six titles to foreground the tested sensitivity, annual context, observed cadence, validation priorities, second-plant experiment and delivered contributions. The conclusion now leads with the extracted indicator and auditable conditional scenario. Retained the uncertainty qualifications, monthly-ground-truth requirement and event/non-event validation need. Updated speaker transitions and oral rehearsal. Figures, source data, assumptions and calculations are unchanged. Wording avoids claims of quantified predictive uncertainty, proven scaling or validated event detection.

## Full-deck editorial pass

Applied no-ai-slop to the live main deck and appendices, prioritizing titles. Removed rhetorical setups, repeated numbering and abstract wording; shortened selected body copy. Preserved the scientific distinctions, figures, numbers, source references, slide order and user-requested closing quotation. See EDITORIAL_REVIEW.md for every title change and the skill evaluation.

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
