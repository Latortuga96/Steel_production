# Copy edit and targeted feedback

## V9 audit follow-up — 4 November 2026

Corrected dataset provenance, retained/rerun status, three PDF destinations, H1 subtraction wording, capacity-assumption context, control specificity limits and direct source links. Harmonized D1 with the two-input mass balance; flagged the unverified 2021 value and clarified scenario segments and proposed thermal-sensor resolution. Notes and generated deliverables updated. Scope, page-by-page changes and verification limits: `AUDIT_V9_CORRECTIONS.md`. Earlier entries below describe preceding revisions.

## Slide 12 calendar redesign — 4 November 2026

Replaced the full-width navy banner and pale cards with an editorial two-column composition. The reported annual total sits separately at left; equal-width calendar halves at right show missing H1 in neutral grey and conditional H2 in deep petrol blue. A terracotta conclusion identifies the missing independent H1 information. Calendar widths encode time, not tonnes. Shortened visible text and updated pointing cues; scientific quantities and scope are unchanged. PDF/HTML regenerated, slide visually inspected, notes and scientific audits passed, and contrast checked under both system colour preferences in Chromium. No new slide-12 overlap or overflow was detected.

## Withdraw unsupported annual comparison — 4 November 2026

Slide 12 now separates the reported 2023 annual total (2.40 Mt), H1 not independently estimated, and the unchanged H2 conditional scenario (1.16 Mt). The assumed 2.394 Mt annual extension has been withdrawn from the main presentation and active build. Annual reporting cannot validate H2 without independent H1 information and matching industrial boundaries. Notes and audits follow this scope. See `ANNUAL_COMPARISON.md`.

The main slide uses a navy reported-total block, a neutral unknown-H1 panel and a blue conditional-H2 panel. No annual prediction bar or subtraction is shown. Earlier entries below record superseded revisions.

## Annual comparison copy and panel colours — 4 November 2026

Applied the no-ai-slop skill to the revised annual comparison. Removed the repeated explanation that both bars cover a full year, shortened the calculation heading, replaced “assumed extension” with “assumed loads”, and replaced the on-slide “post-hoc” / “annual-minus-H2” wording with a plain description of the retrospective H1 addition. Retained the numerical assumptions, source boundary, timing sensitivity and monthly-accuracy limit. The requested closing quotation remains unchanged. The edit preserves the scientific meaning, uses direct labels, removes redundant metacommentary and adds no numerical claim.

Panels now use named shared colour variables: blue for observations/original satellite model, pale peach for assumptions, violet for candidate inference, and stronger peach for the annual total. Labels remain explicit so meaning does not depend on colour alone. The stylesheet declares a light colour scheme and exact print colours. The annual axis unit stays on one line.

`review/color_rendering_qa.json` checks the generated HTML in Chromium with light and dark system preferences; screenshots are `review/annual-html-light.png` and `review/annual-html-dark.png`. Text/bar contrast and panel separation are checked numerically. Direct native Firefox inspection was stopped by the computer-use tool because URL-policy enforcement is unsupported for that browser. No Firefox rendering verification is claimed.

## Current speaker-note and readability review — 4 November 2026

The current deck contains 17 main slides and 41 appendix slides. All 58 note blocks have been reviewed. Main speeches now distinguish what to say from visual cues and optional technical answers; titles, transitions and suggested timing agree with the rehearsal script through a common JSON source. The script uses concrete descriptions of the rank scan, assumed loads, calendar aggregation and missing validation data. The user's requested closing line remains, with a candidate-date qualification. Earlier sections below describe prior revisions.

The acquisition calendar is restored on main slide 13. Slide 14 replaces abstract validation columns with three questions, the records each requires and the comparison to make. Jargon-heavy metrics move to speaker backups. Full review and checks: `SPEAKER_NOTES_REVIEW.md`.

Applied the user's no-ai-slop skill to the live deck, speaker notes and interview answers. The editing pass preserves the 16-slide main sequence and 40 appendices.

## What changed

- Replaced abstract or slogan-like titles with direct descriptions, including “Converting assumed furnace loads into steel output” and “Production accuracy still needs site records.”
- Cut repeated claims that old plots had been retained from the spoken notes. Figure provenance remains in the inventory, source captions and archive.
- Removed filler such as “explicitly” and “actually,” replaced “robust” with the specific background-offset mechanism, and reduced unnecessary binary contrasts and decorative em dashes.
- Kept uncertainty statements where they constrain interpretation. The research question is a real question, and the concluding sentence about heat and assumed loads is preserved because the user explicitly requested it earlier.
- Rewrote interview answers about absolute error, BF2 load, HMM interpretation and collection time in plainer language.

## Five feedback corrections

| Slide | Edit |
|---|---|
| 2 | Study period is labeled separately. Events now run December 2022 → April 2023 → September 2023. |
| 7 | Added a public-run comparison table for BF1 and controls W/E, computed from the committed summary. Retained project p-values and the public eight-block p-value. |
| 10 | Added model-derived endpoint totals to the three largest sensitivity bars. |
| 12 | Enlarged accepted, rejected and acquired-view markers. |
| 14 | Converted the six transfer steps into an editable numbered workflow with arrows. |

The English oral script reserves extra time for slides 7–10. It explains that BF2's 75% load and 55–90% sensitivity bounds are analyst scenarios requiring industrial records for calibration.

## Skill self-check

| Evaluation group | Result |
|---|---|
| Editing principles 1–11 | Pass: meaning, quantities, voice, structure and technical details preserved; cuts target repetition and abstract wording. |
| Words to cut | Pass: banned standalone words removed from live slide copy and interview answers. “Robustness” remains a technical appendix topic. |
| Patterns 1–9 | Pass within the scientific and question-answer format: fewer binary slogans, simpler titles, fewer presentation-production asides, no added importance claims or metaphors. Necessary scientific exclusions and the user-requested closing quotation remain. |
| Final-read checks 1–4 | Pass: natural spoken wording, varied sentence structure, complete edited deck and notes delivered, changes recorded here. |
| Detect-only check | Not applicable: the user requested editing. No authorship judgment or AI-detector score is made. |

Numeric calculations and the original figure files retain their previous checks. Only two new chart renderings change visually: sensitivity labels and acquisition-marker sizes. Controls in slide 7 use the same committed public summary. The PDF and contact sheets are regenerated and checked after the edits.

## Slide 6 design and writing pass

Recomposed the workflow as two input blocks on the left, an explicit daily calculation in the centre and the conditional total on the right. Blue marks observations, purple the inferred date, orange the assumptions. Orthogonal vector connectors merge the two inputs. The central model shows load-regime selection, conversion and daily site capping; monthly aggregation connects it to the unchanged 1.16 Mt total.

Applied the no-ai-slop skill to the slide and its speaker notes: shortened the title, removed the repeated closing summary, used concrete process verbs and retained the specific scientific qualifications. The scientific-writing skill was not found among available or local skills; a direct scientific review checked product level, candidate-date uncertainty, assumed loads, conversion order, aggregation and the absence of monthly ground truth. No new findings, inputs or calculations were introduced. The complete edited slide is in slides.qmd and its preview is review/slides/slide-06.png.

Writing checks passed: preserved meaning and numbers; no promotional claims, filler, invented calibration or probability interpretation. Notes match the new spatial order. Only slide 6 was redesigned; appendix D1 and other slides remain unchanged.

## Closing narrative, slides 11–16

Reworded six titles to foreground the tested sensitivity, annual context, observed cadence, validation priorities, second-plant experiment and delivered contributions. The conclusion now leads with the extracted indicator and auditable conditional scenario. Retained the uncertainty qualifications, monthly-ground-truth requirement and event/non-event validation need. Updated speaker transitions and oral rehearsal. Figures, source data, assumptions and calculations are unchanged. Wording avoids claims of quantified predictive uncertainty, proven scaling or validated event detection.

## Full-deck no-ai-slop pass

Reviewed all 57 live slide texts and titles. Made 41 title edits: shortened abstractions, removed rhetorical questions and duplicate appendix numbering, and named the observable or calculation. Left the cover, clear asset labels and concise technical headings intact. Cut repeated main-slide summaries, vague future-work language and rhetorical questions in appendix copy. Kept statistical uncertainty explicit in slide 8 after shortening its title.

| PDF page | Previous title | Edited title |
|---|---|---|
| 2 | Can satellites help when monthly production is unavailable? | Estimating steel production without monthly records |
| 4 | BF1’s hot signal becomes rare after early September | Bright SWIR detections at BF1 become rare after early September |
| 5 | BF1 declines sharply; BF2 has no equivalent regime change | BF1’s SWIR indicator drops; BF2 remains variable |
| 6 | From satellite evidence to a production scenario | Combine satellite timing with industrial assumptions |
| 7 | Measuring SWIR activity around each furnace | Extracting a local SWIR contrast |
| 8 | 5 September leads the scan; significance is not established | BF1’s candidate change is near 5 September |
| 9 | Converting assumed furnace loads into steel output | From assumed furnace loads to daily steel output |
| 10 | The modeled BF1 reduction roughly halves monthly output | The assumed BF1 load reduction roughly halves monthly output |
| 11 | BF2 load drives the largest tested production sensitivity | BF2 load matters most within the tested ranges |
| 12 | Annual reporting puts the scenario in context | Annual production and the six-month scenario |
| 13 | 57 usable observations show the available monitoring cadence | 57 usable dates, with a median gap of three days |
| 14 | Three priorities for validating production estimates | Testing tonnage, load assumptions and false alarms |
| 16 | Satellite activity evidence and an auditable production scenario | Satellite activity and a conditional 1.16 Mt steel scenario |
| 20 | A2 · 73 acquisitions; cloud screening determines usable views | A2 · 73 acquisitions before pixel screening |
| 21 | A3 · After pixel checks, 57 of 73 dates are usable | A3 · 57 dates pass both furnace QA checks |
| 22 | A4 · Q2 · Observations every 3 days; weekly review proposed | A4 · Median usable gap: 3 days; weekly review proposed |
| 24 | B2 · Each furnace has its own zone and background | B2 · Furnace targets and local background rings |
| 25 | B3 · 1. Measure a SWIR activity indicator | B3 · Extracting the SWIR indicator |
| 26 | C1 · Full optical diagnostics: activity, controls and HMM | C1 · SWIR indicators, controls and HMM |
| 27 | C2 · Scene by scene: the largest drop is at BF1 | C2 · BF1 has the largest observed decline |
| 28 | C3 · BF1 drop fits the idling; significance not established | C3 · BF1 change candidate and statistical support |
| 29 | C4 · 2. Locate a candidate activity change | C4 · Scanning for one activity change |
| 30 | C5 · Rank-based split and two-state optical model | C5 · Rank-based change scan and optical-state HMM |
| 31 | C6 · Retrospective plausibility check (reported results) | C6 · Reported BF2 backtest results |
| 34 | D2 · 3. Convert assumed load into daily steel | D2 · From assumed load to daily steel output |
| 35 | D3 · 4. Sum daily scenarios into monthly tonnes | D3 · Daily rates and monthly production scenarios |
| 36 | D4 · Assumed loads imply lower output after the split | D4 · Production under the assumed BF1 load change |
| 38 | D6 · Daily site capping preserves the production total | D6 · Apply the site cap before monthly aggregation |
| 39 | E1 · Scenario ranges do not establish tonnage accuracy | E1 · Production ranges under different assumptions |
| 40 | E2 · Optical state read as operation: 41 % more | E2 · Mapping optical state to operation raises output by 41% |
| 42 | E4 · Monthly view: BF1 falls about 2.5- to 5-fold, BF2 does not | E4 · BF1’s monthly median SWIR indicator falls 2.5- to 5-fold |
| 43 | E5 · One-at-a-time endpoints (1/2) | E5 · Sensitivity to one input at a time (1/2) |
| 44 | E6 · One-at-a-time endpoints (2/2) | E6 · Sensitivity to one input at a time (2/2) |
| 45 | F1 · Reprocessing check: same best split with the default mask | F1 · Both runs select 5 September with the default mask |
| 46 | F2 · Quality assurance: what is checked, and what is not | F2 · Pixel, sensitivity and reproduction checks |
| 47 | F3 · Q3 · Limitations, ranked, and what would alleviate them | F3 · Limitations and tests to address them |
| 50 | G1 · Steel output is only reported yearly, and 2023 was weak | G1 · Annual steel output for the Méditerranée reporting unit |
| 52 | G3 · Annual-report comparison and boundary limits | G3 · Annual output and reporting boundaries |
| 53 | G4 · Methods tested and options for further work | G4 · Methods tried and proposed follow-up tests |
| 56 | G7 · Facility and control geometry | G7 · Furnace, plant and control polygons |
| 57 | G8 · References and dated source records | G8 · References |


Skill evaluation: all applicable meaning, voice, clarity, specificity, filler, attribution and formatting checks passed. Scientific negatives remain where they state a material limitation. Technical feature names remain unchanged. The closing quotation is retained under the user's earlier explicit instruction; it is an exception to the skill's preference against aphoristic endings. Source records and bibliography wording retain their attributed context. No model data, calculations or figure files were rewritten. The full edited deliverables are slides.qmd and slides-preview.pdf.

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
