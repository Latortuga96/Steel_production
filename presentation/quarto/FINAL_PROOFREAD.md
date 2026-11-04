# Final slide-by-slide proofread — 4 November 2026

## V9 audit follow-up — 4 November 2026

Corrected dataset provenance, retained/rerun status, three PDF destinations, H1 subtraction wording, capacity-assumption context, control specificity limits and direct source links. Harmonized D1 with the two-input mass balance; flagged the unverified 2021 value and clarified scenario segments and proposed thermal-sensor resolution. Notes and generated deliverables updated. Scope, page-by-page changes and verification limits: `AUDIT_V9_CORRECTIONS.md`. Earlier entries below describe preceding revisions.

Current scope correction — 4 November 2026: Slide 12 now separates the reported 2023 annual total (2.40 Mt), H1 not independently estimated, and the unchanged H2 conditional scenario (1.16 Mt). The assumed 2.394 Mt annual extension has been withdrawn from the main presentation and active build. Annual reporting cannot validate H2 without independent H1 information and matching industrial boundaries. Notes and audits follow this scope. See `ANNUAL_COMPARISON.md`.

All 58 rendered pages were inspected individually at 1600×900, including the 17 main slides and 41 appendix slides. Changed pages were re-inspected after regeneration. The review covers spelling, wording, line breaks, labels, units, alignment, text/image placement, chart readability, source distinctions and consistency of reported versus modeled quantities. The original scientific figures remain byte-for-byte unchanged.

## Checks and limits

- `review/layout_qa.json`: 58 source/print/PDF pages, 17 main slides; no missing images, broken internal links, browser errors, detected page overflows or PDF text outside page bounds.
- `review/overlap_qa.json`: DOM text fragments checked against other text and image boxes across all 58 slides. Extra clearance removed the appendix-value intersections. The one remaining candidate is between the cover title's two font rectangles: its rendered glyphs are visibly separate. External SVG interiors were checked visually, not by that DOM check.
- `scripts/audit_speaker_notes.py`: all 58 notes match the canonical source; Markdown copies and rehearsal script are consistent; regeneration is deterministic. The 18:55 allocation remains a suggestion, not measured rehearsal time.
- `scripts/audit_final_deck.py`: original hashes, annual-chart scale/links, daily/monthly accounting and all sensitivity endpoints checked. D4's revised timing caption and E5/E6 output endpoints are explicitly checked against frozen data. The 45 software tests and 11-table reproduction are previous results verified by this audit; they were not rerun for the proofread.
- No model input or result changed. This pass does not supply missing monthly production truth or establish statistical significance, tonnage accuracy or alert performance. Existing source-verification qualifications remain in the deck; this was not a fresh verification of every external reference.

## Page checklist

| PDF page | Slide | Review outcome |
|---|---|---|
| 1 | Opening | Cover contrast, title line separation and credits checked; font-box warning is not a visible glyph collision. |
| 2 | Estimating steel production without monthly records | Study period, event chronology, missing labels and fit-order caveat checked. |
| 3 | Two blast furnaces at Fos-sur-Mer | True-colour/SWIR channels, location, furnace callouts and SWIR inset checked. |
| 4 | Bright SWIR detections at BF1 become rare after early September | Dates, fixed colour channels, mapped outlines and October exception checked. |
| 5 | BF1’s SWIR indicator drops; BF2 remains variable | Run-specific counts, medians, legend, shared scales and candidate annotation checked. |
| 6 | Combine satellite timing with industrial assumptions | Shortened aggregation label to give it clearance beside the model block; connectors and conditional total checked. |
| 7 | Extracting a local SWIR contrast | Extraction formula, masks, units, legend and QA threshold checked. |
| 8 | Detecting changes in satellite-derived activity | Method/result distinction, normalized-rank axis, dates and limited support checked. |
| 9 | From a candidate change to two assumed production regimes | Loads, daily rates, conversion, cap and unverified capacity basis checked. |
| 10 | From daily load scenarios to monthly steel totals | September 4/26 days, month-length effect, contribution labels and H2 sum checked. |
| 11 | BF2 load has the largest effect within the tested ranges | Top-five sensitivity endpoints, BF2 example and non-probabilistic interpretation checked. |
| 12 | Reported annual output and our six-month estimate | Reported/model/calculated labels, common scale, missing H2 actual and sources checked. |
| 13 | Usable satellite views arrive unevenly | Acquisition calendar, QA symbols, usable counts, gaps and collection-time caveat checked. |
| 14 | What would tell us whether the estimates are right? | Question/records/check rows, font size and unknown-error conclusion checked. |
| 15 | How to test the method at another BF–BOF plant | Added bottom clearance in the input box; both data paths and held-out branch checked. |
| 16 | Satellite activity and a conditional 1.16 Mt steel scenario | Shortened validation sentence to avoid an awkward wrap; requested quotation preserved. |
| 17 | Discussion | Discussion title, contrast and appendix/reference navigation checked. |
| 18 | Technical appendices | Appendix A–G labels, alignment and target links checked. |
| 19 | A1 · Data sources | Data roles, reporting year, capacity date and no-monthly-label statement checked. |
| 20 | A2 · 73 acquisitions before pixel screening | Added clearance below acquisition KPIs; cloud legend, band count and UTC labels checked. |
| 21 | A3 · 57 dates pass both furnace QA checks | Added clearance below large coverage values; percentages, monthly counts and run distinction checked. |
| 22 | A4 · Acquisition QA and offline collection time | Timeline, detailed gaps, collection time and missing-activity caveats checked. |
| 23 | B1 · Hot surfaces stand out in shortwave infrared | Band labels, illustrative radiance plot and reflectance caveat checked. |
| 24 | B2 · Furnace targets and local background rings | Public-grid pixel counts, ring/mask legend and supplied-grid distinction checked. |
| 25 | B3 · Extracting the SWIR indicator | Extraction steps, threshold, formula and uncalibrated-proxy caveat checked. |
| 26 | C1 · SWIR indicators, controls and HMM | Retained diagnostics, control amplitudes, hot-state limitation and caption checked. |
| 27 | C2 · BF1 has the largest observed decline | Retained series, legend, October point and caption checked. |
| 28 | C3 · BF1 change candidate and statistical support | Added clearance below statistics; medians, block p-values and event-month caveat checked. |
| 29 | C4 · Scanning for one activity change | Admissible scan, before/after medians and uncertain-date status checked. |
| 30 | C5 · Rank-based change scan and optical-state HMM | Explicitly names 4- and 8-view permutation blocks; HMM parameters and panel fit checked. |
| 31 | C6 · Reported BF2 backtest results | Backtest dates, statistical values, window restriction and retained-result status checked. |
| 32 | C7 · Timing depends on the variable and spatial mask | Sensitivity provenance, hot-pixel denominators and own-date control comparisons checked. |
| 33 | D1 · Method overview | Clarifies that timing and assumptions jointly determine tonnes; workflow checked. |
| 34 | D2 · From assumed load to daily steel output | Hot-metal/charge/steel example, scrap denominator, yield and rounded units checked. |
| 35 | D3 · Daily rates and monthly production scenarios | Daily regimes, exact calendar counts and nonbinding central cap checked. |
| 36 | D4 · Production under the assumed BF1 load change | Replaced ambiguous old timing caption with current 1.053–1.197 Mt project profile; KPI spacing and stress distinction checked. |
| 37 | D5 · Assumed production inputs | Industrial assumption bounds, units and provenance caveats checked. |
| 38 | D6 · Apply the site cap before monthly aggregation | Cap order, daily accounting, no-change stress and zero central binding days checked. |
| 39 | E1 · Production ranges under different assumptions | Identifies the retained public timing comparison separately from the current project profile; range labels checked. |
| 40 | E2 · Mapping optical state to operation raises output by 41% | Added clearance below model totals; conditional mapping and diagnostic labels checked. |
| 41 | E3 · Production totals by model | Model totals, scenario spans and no-prediction-error caveat checked. |
| 42 | E4 · BF1’s monthly median SWIR indicator falls 2.5- to 5-fold | Caption explicitly calls the split a candidate with significance not established; chart and source checked. |
| 43 | E5 · Sensitivity to one input at a time (1/2) | Readable parameter labels, percentages, capacity units and separators; exact output endpoints checked. |
| 44 | E6 · Sensitivity to one input at a time (2/2) | Readable parameter labels, percentages, capacity units and separators; exact output endpoints checked. |
| 45 | E7 · Sensitivity to all ten tested inputs | Ten-factor labels, endpoints, reference line and scenario-span caveat checked. |
| 46 | F1 · Both runs select 5 September with the default mask | Qualifies matched tonnage by common date AND industrial assumptions; counts, tables and retained-result caveats checked. |
| 47 | F2 · Pixel, sensitivity and reproduction checks | QA/reproduction scope and unvalidated physical/operational claims checked. |
| 48 | F3 · Limitations and tests to address them | Limitations table, remedies, historical gaps and no cross-site evaluation checked. |
| 49 | F4 · Supported findings and remaining unknowns | Supported/unknown claims, hot-pixel counts and no-blind-validation statement checked. |
| 50 | F5 · Reproducing the calculations | Reproduction commands, paths and stated exclusions checked. |
| 51 | G1 · Annual steel output for the Méditerranée reporting unit | Annual-report boundary, later capacity and unverified historical value caveats checked. |
| 52 | G2 · Reported furnace stops and restarts | Event months, study-window position and fit/validation distinction checked. |
| 53 | G3 · Annual output and reporting boundaries | Explicitly states the H1 residual is subtraction, not reported output; boundary grammar and KPI spacing fixed. |
| 54 | G4 · Methods tried and proposed follow-up tests | Removed unsupported preregistration wording; completed versus proposed methods checked. |
| 55 | G5 · Regional context | Map labels, scale bar and source caption checked. |
| 56 | G6 · Mapped industrial assets | Mapped names, bands, scale bars and OSM attribution checked. |
| 57 | G7 · Furnace, plant and control polygons | Geometry labels, furnace separation, scale bar and source caption checked. |
| 58 | G8 · References | Added the 2022–2024 direct-report source record; reference numbering and text fit checked. |
