# Presenter notes

Suggested main-talk allocation: **18:55** for 17 slides. This is a rehearsal plan, not a measured delivery time. It includes pointing and pauses; optional answers and appendix discussion are outside this allocation. Edit `speaker_notes.json`, then run `scripts/assemble_final_deck.py` to regenerate all note files.

## 1. Opening

**Suggested time: 0:00–0:30 (30 s).**

**Say**

This study asks what Sentinel-2 can tell us about steel production at Fos-sur-Mer from July to December 2023. I use satellite observations to examine activity changes, then combine candidate timing with stated industrial assumptions to calculate production scenarios. The imagery does not directly measure steel tonnage.

**Point to**

The site and study period on the cover.

**If asked — outside the main schedule**

The background is the supplied 8 July 2023 B12/B11/B8A composite on a 20 m display grid. It is not a temperature map.

**Transition**

The industrial question starts with the missing monthly production records.

## 2. Estimating steel production without monthly records

**Suggested time: 0:30–1:30 (60 s).**

**Say**

QAIrbon needs production estimates when monthly operator figures are unavailable. The site has two blast furnaces feeding an integrated steelworks. BF means blast furnace; BOF is the downstream basic oxygen steelmaking route. The target here is crude steel, although the satellite observes activity around upstream furnaces.

The timeline gives the reported context: BF2 idled in December 2022 and restarted in April 2023; BF1 was reportedly idled in September 2023. These reports give months, not exact event days. I knew that history, but did not supply event dates to the primary image-based fit. This remains a retrospective study. No monthly site production records are available to measure tonnage error.

**Point to**

Read the timeline in date order; distinguish the July–December target window from earlier context.

**If asked — outside the main schedule**

Do not describe the annual 2.4 Mt reporting-unit total as monthly site ground truth. Reported dates enter historical search-window context and the separate annual-constrained exercise, so those are not blind validation either.

**Transition**

First, locate the two assets and compare what the satellite sees.

## 3. Two blast furnaces at Fos-sur-Mer

**Suggested time: 1:30–2:25 (55 s).**

**Say**

Fos-sur-Mer is on the Mediterranean coast of France. These panels show the same supplied acquisition on 8 July: true colour on the left, and a shortwave-infrared false-colour composite on the right. The furnace outlines come from dated OpenStreetMap records.

Very hot materials can stand out in SWIR, which makes these bands useful for inspecting industrial activity. Reflected sunlight and surface properties also affect brightness. The bright features near the mapped furnaces may include hot-material handling. Their presence does not by itself establish furnace operation, temperature or production.

**Point to**

Point to BF1 and BF2 in both panels, then the Why SWIR inset.

**If asked — outside the main schedule**

The SWIR display channels are red B12, green B11 and blue B8A. The imagery and footprints are projected for display with metric scale bars. OSM provides asset labels, not operating-state measurements.

**Transition**

Now compare the same neighbourhoods across acquisition dates.

## 4. Bright SWIR detections at BF1 become rare after early September

**Suggested time: 2:25–3:20 (55 s).**

**Say**

Read each row across the dates: BF1 above, BF2 below. The displayed channels are red B12, green B11 and blue B8A, with fixed scaling across dates. This is a three-band colour composite; the B12 minus B11 indicator is calculated separately.

Bright BF1 detections become less frequent after early September. BF2 remains intermittently bright. The strong BF1 observation on 14 October is retained: BF1 is not permanently optically dark after the candidate change. These eight images illustrate the pattern; they are not the complete observation series.

**Point to**

Show the dates and the October BF1 exception; distinguish the mapped outlines from nearby bright pixels.

**If asked — outside the main schedule**

These chips come from the retained public-archive rendering. Fixed channel upper stretches are 0.55/0.45/0.40; each chip spans 380 m. A bright feature can lie near or outside the extraction zone.

**Transition**

The next chart includes all usable observations from that public rerun.

## 5. BF1’s SWIR indicator drops; BF2 remains variable

**Suggested time: 3:20–4:30 (70 s).**

**Say**

Both furnace panels use the same scale. Each point is a usable view from the public rerun. Filled points contain at least one threshold-defined hot pixel; hollow points do not. The dashed line is the selected candidate date, while the shaded September month comes from the reported event history.

At this split, BF1's median contrast falls from 0.096 to 0.014. BF2 remains variable, and its own scan prefers no single change. Its median also falls at the BF1 split, so I am not claiming that BF2 is unchanged in every respect. The horizontal segments are sample medians, not a continuous reconstruction.

The supplied-image run has different medians and usable counts. I keep the runs separate; both cover the same acquisition period.

**Point to**

Read the shared scale, marker key and October BF1 point before discussing the medians. Start with the public-archive provenance heading. This retained series is not the supplied rank series used on slide 8.

**If asked — outside the main schedule**

Public BF1/BF2 usable counts are 51/50, with 50 joint dates. Supplied counts are 57/58, with 57 joint dates; BF1 medians are 0.055/0.013. Default masks select the same candidate date, but this is not independent industrial validation.

**Transition**

The workflow connects those satellite observations with the industrial assumptions needed for tonnes.

## 6. Combine satellite timing with industrial assumptions

**Suggested time: 4:30–5:25 (55 s).**

**Say**

There are two inputs on the left. The upper block contains satellite observations and inferred candidate timing. The lower block contains assumed capacities, loads, scrap, yield and the site ceiling.

Both enter the daily industrial calculation. The date selects which assumed BF1 load regime applies; it does not estimate the load percentage. The model converts hot metal to steel, combines the furnaces and applies the daily site cap. Monthly aggregation gives the 1.16 Mt six-month scenario at the right. Both the timing and the industrial assumptions affect that total. Its monthly accuracy is unknown.

**Point to**

Trace both left inputs into the dark central block, then follow the monthly-aggregation arrow.

**If asked — outside the main schedule**

BF2 stays at its assumed central load throughout the primary scenario. The optical-state HMM is a separate diagnostic and does not generate the primary load values.

**Transition**

The first calculation is the local SWIR indicator.

## 7. Extracting a local SWIR contrast

**Suggested time: 5:25–6:35 (70 s).**

**Say**

The white polygon is the mapped furnace building. The orange target extends 40 metres beyond it. The blue local-background ring runs from 80 to 180 metres, excluding nearby buildings, water and invalid pixels.

For each accepted date, I average the three largest target B12 minus B11 values and subtract the ring median of that same difference. A target needs at least 80% clear pixels after cloud and pixel-quality screening.

The difference identifies B12 contrast relative to B11; the ring subtraction adjusts for the local background. This is an exploratory radiometric indicator, not a calibrated temperature, operating probability or load measurement. Solar reflection, seasonality, processing effects and nearby hot material can still affect it.

**Point to**

Trace target, ring and exclusions, then the formula and 80% acceptance rule.

**If asked — outside the main schedule**

The displayed supplied-grid counts are 40/40 and 43/43. The retained public masks have 44/46 target pixels because their grid differs. B12−B11 has not been shown superior to TOA-radiance alternatives; do not claim that differencing removes all solar/background effects.

**Transition**

Repeating this extraction produces the series used by the change scan.

## 8. Detecting changes in satellite-derived activity

**Suggested time: 6:35–8:20 (105 s).**

**Say**

This slide explains the change-detection method; the BF1 date is its case-study output. First, rank the SWIR values to reduce the influence of extreme magnitudes. The chart shows the 57 supplied-run ranks divided by 57, not the original SWIR amplitude. The earlier raw-value plot used the separate public rerun.

Second, scan possible before/after splits, requiring at least eight usable observations on each side. Fit the two mean rank levels and choose the split with the lowest within-segment squared loss. Third, compare that model with no change using BIC, run block permutations and examine mask/feature sensitivity.

For BF1, the leading split lies between the 4 and 6 September acquisitions. The graph marks 5 September as a representative midpoint, not an observed shutdown time. The BIC gain is 9.2; p-values are 0.056 and 0.122 with four- and eight-view blocks. Statistical significance is not established, and controls also show changes. No event date entered this fit, but the known history prevents a blind-validation claim.

**Point to**

Follow steps 1–3; identify the dots, fitted mean-rank lines and candidate annotation. Then read the smaller case-study and interpretation panels. Identify the supplied dataset and 57 BF1 dates before explaining the scan.

**If asked — outside the main schedule**

Average ranks preserve ties, not amplitudes. Each of 499 block permutations repeats the full admissible date scan; this addresses the scan under an approximate block-exchangeable null, not all mask/feature selection or seasonal confounding. Public hot-pixel and control results remain in C7. Controls have their own November split dates.

**Transition**

The next model uses the candidate calendar date to select between assumed loads.

## 9. From a candidate change to two assumed production regimes

**Suggested time: 8:20–10:00 (100 s).**

**Say**

The date from the previous analysis selects a model regime; it does not supply the load percentages. The model uses 5 September as its representative switch date.

Before it, BF1 and BF2 are both assigned 75% load, giving about 9,089 tonnes of modeled crude steel per day. After it, BF1 receives a 3% residual allowance and BF2 remains at 75%, giving about 4,727 tonnes per day. The residual is a scenario convention, not observed shutdown production.

Both cases use 2.0 Mt of hot-metal capacity per furnace per year, 15% scrap in total metallic charge and 94% yield. The exact 2023 capacity basis is unverified. Loads and conversion factors are analyst assumptions, not values calibrated from SWIR.

Combine the hot-metal streams, include scrap, apply yield, then cap daily site steel output. The effective ceiling is 3.6 Mt/year, about 9,863 tonnes per day; neither displayed central rate reaches it.

**Point to**

Compare BF1 and BF2 across the two panels before reading their shared assumptions and the secondary equation.

**If asked — outside the main schedule**

The ceiling is 4.0 Mt/year × 90% assumed availability. Scrap is a fraction of metallic charge, so divide hot metal by 0.85; do not add 15% of hot metal. D2 retains the per-active-BF 4,110 → 4,835 → 4,545 t/day example.

**Transition**

Sum those capped daily rates within each calendar month.

## 10. July–December 2023: six monthly steel estimates

**Suggested time: 10:00–11:25 (85 s).**

**Say**

These monthly bars sum the daily model from slide 9. Orange and blue allocate downstream steel equivalents to the two hot-metal sources; blast furnaces themselves make hot metal, not separate streams of crude steel.

July and August each give about 282 kt. September is a mixed month: four days use the before-switch regime and 26 use the residual BF1 regime, giving about 159 kt. October to December are about 142–147 kt.

BF2 remains at the assumed 75% load throughout. Its contribution changes between 136 and 141 kt because the months have 30 or 31 days, not because imagery estimated different loads. Summing the six months gives 1.16 Mt, with about 321 kt attributed to BF1 and 836 kt to BF2. These are conditional model outputs.

**Point to**

Read the September annotation, monthly totals and the six-month total. Keep the contribution colours consistent with slide 9.

**If asked — outside the main schedule**

The central calendar-date scenario has 66 days before the switch and 118 after, totaling 184. The precise H2 result is 1,157,631.587 t. Rounded BF1/BF2 contributions need not add exactly to the rounded total. No daily central cap binds; binding cases allocate capped equivalents pro rata.

**Transition**

Now vary the assumptions to see which inputs change that total most.

## 11. BF2 load has the largest effect within the tested ranges

**Suggested time: 11:25–13:10 (105 s).**

**Say**

Start with the BF2 example. Holding all other inputs central, changing assumed load from 55% to 75% to 90% gives about 0.935, 1.158 and 1.316 Mt. The full low-to-high span is 381 kt.

Read the five bars below the same way: vary one input between its documented bounds and keep all others fixed. Endpoints are modeled production totals; the vertical line is the central 1.16 Mt scenario. These are not confidence intervals.

BF2 load has the largest effect within these tested ranges. Varying the candidate date between 12 August and 14 September gives 1.053–1.197 Mt, a span of about 144 kt. Those dates are an exploratory profile, not validated event-date bounds. The ranking depends on the selected ranges.

The remaining factors and complete tornado are in E7, with exact endpoint tables in E5/E6. A scenario with no BF1 reduction at all is a separate structural stress, outside this timing row.

**Point to**

Read one example before comparing bar lengths; distinguish low/high input values from their production endpoints.

**If asked — outside the main schedule**

381 kt is a full span, not ±381 kt, ±33% or a prediction error. More scrap increases modeled metallic charge at fixed hot metal, until a site cap binds. The 75% BF2 load is an analyst choice; operator records are needed to calibrate it.

**Transition**

The annual report provides an external comparison, with an important boundary qualification.

## 12. Annual reporting cannot validate the H2 estimate

**Suggested time: 13:10–14:10 (60 s).**

**Say**

The company reports 2.40 million tonnes for the full year 2023, at Méditerranée reporting-unit level. Our modeled site and that reporting unit have not been shown to have identical boundaries.

The calendar on the right shows the scope of this study. January–June has no independent satellite production estimate in the main analysis. July–December has six monthly model scenarios totaling about 1.16 million tonnes.

Subtracting that scenario from the annual total only creates a residual; it cannot tell us whether the second-half scenario is correct. An assumed first-half load scenario would also depend on unverified industrial inputs.

A useful next step is to analyze the January–June archive with assumptions fixed before annual comparison. Even agreement over a full year would not establish monthly accuracy.

**Point to**

Read the reported full-year total at left. Follow the equal-duration calendar at right: Jan–Jun is unknown; Jul–Dec has the six-month conditional total. Widths encode months, not tonnes. End at the warm-coloured conclusion: independent H1 output is missing.

**If asked — outside the main schedule**

Sentinel-2 archives before July exist; they have not been incorporated into an independent H1 production estimate in the main analysis. The historical BF2 backtest is a separate retained exercise with incomplete reproducibility. The former 1.24 Mt residual was subtraction. A later 1.236 Mt H1 assumption-only extension yielded a 2.394 Mt annual scenario; it has been withdrawn from the main comparison because it supplied no independent satellite H1 and could imply validation. Its calculation is retained only as a superseded experiment, not a current result. The reported annual total is rounded and covers Fos plus Saint-Chély finishing.

**Transition**

Monitoring also depends on when usable observations arrive.

## 13. Usable satellite views arrive unevenly

**Suggested time: 14:10–15:25 (75 s).**

**Say**

The calendar shows why acquisition frequency alone is not enough. Each vertical tick is an acquired image. Coloured dots pass the pixel quality checks for each furnace; the bottom row keeps dates usable for both. Crosses and squares are rejected or missing observations, not inactive furnaces.

Of 73 supplied acquisitions, 57 are jointly usable. Their median gap is three days, but the October gap reaches ten days. Monthly usable counts also fall from thirteen in July to seven in November. These describe this collection, not guaranteed future coverage.

The retrospective scan needs eight usable observations on each side. Collecting eight future views takes a median 24.4 days at eligible starts, about 3.5 weeks. That is collection time, not measured alert delay. Weekly review remains a proposal.

**Point to**

Read acquired ticks, the two furnace QA rows and the joint-pass row. Point to the ten-day October gap, then the collection-time statement below.

**If asked — outside the main schedule**

The usable-gap 90th percentile is five days. Historical reported gaps reached 22 days; those inputs were not fully reproduced here. A causal replay with independent event/non-event labels is needed to measure delays, misses and false alerts.

**Transition**

To judge performance, we need independent records for three separate questions.

## 14. What would tell us whether the estimates are right?

**Suggested time: 15:25–16:35 (70 s).**

**Say**

The table asks what would make each part of this study testable.

First: did activity really change? Compare detected changes with dated furnace events and periods when nothing happened. Count missed events and false alerts, and measure delay using a causal replay. Matched industrial controls help check specificity.

Second: are our assumed loads realistic? Compare them with measured furnace output, scrap and yield. Any calibrated activity-to-load mapping must then work on separate data. SWIR may not identify every industrial input.

Third: how far are the tonnes from reality? Compare estimated and independently reported monthly steel for the same site boundary. Calculate absolute errors and signed bias against simple baselines. Without those monthly records, the error on our 1.16 Mt scenario remains unknown. These checks are proposed work.

**Point to**

Read one row at a time from question to records to check. Finish with the sentence stating that tonnage error is unknown.

**If asked — outside the main schedule**

MAE is mean absolute error, RMSE is root mean squared error, and bias is the mean signed prediction error. Monthly totals cannot supply exact shutdown labels. More sensors are useful only if they improve these independent tests.

**Transition**

The next diagram reserves a whole plant for that evaluation.

## 15. How to test the method at another BF–BOF plant

**Suggested time: 16:35–17:55 (80 s).**

**Say**

Follow the two paths. Prepare comparable BF–BOF site inputs, then reserve the evaluation plant before fitting anything. The upper branch uses training plants to calibrate loads and seasonal/control rules, then freezes thresholds, features and model settings. The lower branch keeps the reserved plant's outcomes out of calibration.

The frozen method and the held-out observations meet at evaluation. Compare scenarios and alerts with independent records: monthly tonnage error, false alerts, event recall, delay and missing-data coverage.

The required production records are not currently available. Without them, evaluate documented events and labeled non-event periods, but do not report monthly tonnage error. With enough plants, repeat the procedure leaving one plant out each time, fitting settings only on the other plants. This diagram is a proposed protocol, not measured cross-site performance.

**Point to**

Trace training through the freeze block, then the independent lower test branch into evaluation.

**If asked — outside the main schedule**

Seek site-level monthly steel/hot-metal production, scrap/process records and dated event logs, with verified boundaries and units. Labels are held back from model selection as well as fitting. EAF/DRI need different observables and mappings; the proposed transfer test is BF–BOF-specific.

**Transition**

The conclusion brings together the work completed and the next test.

## 16. Satellite activity and a conditional 1.16 Mt steel scenario

**Suggested time: 17:55–18:45 (50 s).**

**Say**

This study produced a quality-screened satellite activity indicator, an analyzed BF1 change candidate and a daily industrial model with traceable assumptions. Under those inputs, the six-month scenario totals about 1.16 Mt. Sensitivity tests identify BF2 load as the largest driver within the tested ranges.

The activity change is consistent with the reported September month. Monthly site records and independent event tests are needed to measure quantity and alert performance. The closing line refers to a candidate date, not a confirmed shutdown day.

“Heat can roughly date a furnace change. The tonnes came from assumed loads; the imagery only set the date.”

**Point to**

Read the three contribution/validation lines; retain the user-requested closing quotation with its qualification.

**If asked — outside the main schedule**

Timing also changes the total because it determines the number of days in each assumed regime. The imagery does not calibrate load magnitude.

**Transition**

I can open the technical appendix for questions.

## 17. Discussion

**Suggested time: 18:45–18:55 (10 s).**

**Say**

Thank you. I can go into the radiometry, change scan, industrial assumptions, sensitivity analysis or validation plan.

**Point to**

Use the appendix, references and reproducibility links as needed.

**If asked — outside the main schedule**

The defense guide covers the six likely scientific objections; the wider question sheet has 27 questions.

## 18. Technical appendices

**Answer — for questions only**

Choose the appendix by the question: A data/QA, B SWIR extraction, C temporal inference, D industrial accounting, E sensitivity, F reproduction and validation limits, G industrial context. The main talk ends after 17 slides; this index is PDF page 18. E7 holds the complete tornado; A4 holds the full acquisition timeline.

## 19. A1 · Data sources

**Answer — for questions only**

Sources. Supplied imagery anchors the original run. Public L2A reprocessing and source documents provide separate observations and reported context. OSM identifies mapped buildings, not process activity or annual capacity. Preserve distinctions between reported values and analyst assumptions.

## 20. A2 · 73 acquisitions before pixel screening

**Answer — for questions only**

This chart describes scene-wide cloud cover across the 73 acquisitions, not target-level acceptance. Pixel QA decides whether each furnace is usable. Main slide 13 shows the restored per-furnace acquisition timeline; A3 gives coverage totals and A4 adds collection-time details.

## 21. A3 · 57 dates pass both furnace QA checks

**Answer — for questions only**

Joint usable dates are 57 of 73, distributed 13/10/10/9/7/8 across months. A rejected target observation does not imply the furnace was off.

## 22. A4 · Acquisition QA and offline collection time

**Answer — for questions only**

Acquisitions average about 2.5 days apart across 73 scenes in 184 days; joint usable views have a median gap about three days. The original weekly indicator and monthly scenario proposals remain unvalidated. Extra Landsat SWIR views and causal detectors are future tests, not demonstrated latency improvements. Eight future views take a median 24.4 days among eligible uncensored starts. Historical gaps up to 22 days are retained reported results.

## 23. B1 · Hot surfaces stand out in shortwave infrared

**Answer — for questions only**

The curves illustrate blackbody radiance, while the pipeline features use L2A reflectance. They do not retrieve site temperatures. Emissivity, subpixel hot area, sunlight, atmosphere and saturation remain unresolved. Do not apply a radiance-band crossing temperature as a cutoff to the reflectance proxy. TransitionZero supplies prior motivation, not validation of this site.

## 24. B2 · Furnace targets and local background rings

**Answer — for questions only**

Original mask visual retained on its original public display grid, with BF1 44 and BF2 46 target pixels. The supplied reference grid used by the fresh main-slide visual has 40 and 43 pixels. Do not swap counts across grids. Footprints are dated OSM; target extension is 40 m and background is 80–180 m with exclusions. The hotspot lies at the edge of BF1’s buffered zone, rather than on the mapped building. OSM outlines do not establish which process emits the signal. Call this a furnace-neighbourhood indicator: masks, top-three extremes, nearby hot material and geolocation can change the series. Seasonal and industrial attribution need independent checks.

## 25. B3 · Extracting the SWIR indicator

**Answer — for questions only**

Continuous bands are aligned to B12; categorical masks use nearest-neighbour resampling. Screen target pixels and local background before extracting the top-three contrast. The acceptance threshold applies to clear target coverage, not just scene metadata.

## 26. C1 · SWIR indicators, controls and HMM

**Answer — for questions only**

Original public-rerun optical diagnostics retained, including vegetated controls and the HMM diagnostic. The near-one hot-state probability does not track known production regimes and must not be relabeled as calibrated furnace operation. Control shifts constrain specificity.

## 27. C2 · BF1 has the largest observed decline

**Answer — for questions only**

Original simplified BF1/BF2 public-rerun series retained unchanged for provenance. The new main plot adds consistent scales, explicit run identifiers, before/after medians and the October exception. Neither plot is an independently calibrated production measurement.

## 28. C3 · BF1 change candidate and statistical support

**Answer — for questions only**

Supplied BF1 has 57 usable observations, medians 0.055 before and 0.013 after, ΔBIC 9.2 and block p-values 0.056/0.122. The best split lies between the 4 and 6 September views; 5 September is the reported midpoint convention. These results do not establish statistical significance or an exact shutdown day. Mask/feature choices and control changes limit specificity.

## 29. C4 · Scanning for one activity change

**Answer — for questions only**

The scan minimizes within-segment squared loss on average ranks divided by n, requiring eight usable observations per side. Compare one change with no change using the implemented BIC score. Every block permutation repeats the full date scan. This preserves some within-block dependence but does not account for all feature/mask selection or establish a stationary seasonal null.

## 30. C5 · Rank-based change scan and optical-state HMM

**Answer — for questions only**

The change scan and HMM answer different questions. The HMM uses a clipped continuous background-normalized score with fixed N(0,1)/N(3,1) emissions and retrospective forward/backward smoothing. A score can remain positive without threshold-defined hot pixels. Its high-state probability is not calibrated to furnace operation. The primary production scenario uses the candidate date plus assumed loads, not HMM probabilities.

## 31. C6 · Reported BF2 backtest results

**Answer — for questions only**

Reported historical backtest retained, not independently rerun: detailed W1/W2 result tables and full historical inputs are absent. BF2 decline candidate 14 December 2022 has delta BIC 21, p 0.014; restart candidate 5 April 2023 has delta BIC 5.6, p 0.19. Reports establish months, not exact days; search windows constrain dates. Controls also flag changes (3/4 vegetated, 3/8 all non-event controls). This is neither blind validation nor tonnage validation.

## 32. C7 · Timing depends on the variable and spatial mask

**Answer — for questions only**

The table compares mask/feature sensitivity; the lower public-rerun chart counts dates with at least one hot pixel, not numbers of hot pixels or percent operating time. BF1 changes from 11/22 to 2/29 dates; BF2 from 14/22 to 16/28. The public control table scans each area's own best date: W on 4 November, E on 12 November. Small orderly shifts can rank-separate strongly. Public p=.274 is a retained eight-view result whose detailed experiment table is absent. No calibrated false-alarm rate follows. The controls have smaller amplitudes but stronger rank separation in some tests; this does not establish industrial specificity. Their November dates also differ from BF1. A classifier of industrial events would need seasonal baselines, stable controls and event/non-event labels; this scan alone only detects shifts.

## 33. D1 · Method overview

**Answer — for questions only**

The workflow combines inferred timing with independent assumed capacities, loads, scrap, yield and site availability. Timing selects the number of days in each assumed regime and therefore also affects the total. No monthly labels calibrate the 1.16 Mt scenario, and the imagery does not estimate load magnitude.

## 34. D2 · From assumed load to daily steel output

**Answer — for questions only**

For one assumed active furnace: 2,000,000 × 0.75 / 365 gives 4,109.589 t hot metal/day. Divide by 0.85 because hot metal supplies 85% of metallic charge, then multiply by 0.94 for 4,544.722 t crude-steel equivalent/day. Combine both furnaces before the daily site cap. The 3% residual BF1 load is a scenario convention, not measured shutdown production.

## 35. D3 · Daily rates and monthly production scenarios

**Answer — for questions only**

The central model uses the calendar date 5 September as the switch: four September days before it and 26 after it, giving 159,247.059 t. Across July–December there are 66 before-switch days and 118 after-switch days, totaling 184. Sum capped daily output into months. The central 9,863.014 t/day cap does not bind. These day counts are exact for this calendar-date scenario, not observed furnace-state durations.

## 36. D4 · Production under the assumed BF1 load change

**Answer — for questions only**

The 0.56–2.32 Mt span combines parameter and structural choices and has no probability interpretation. Do not call its envelope a confidence interval. The caption now uses the current project rank-profile dates, 12 August–14 September, giving 1.053–1.197 Mt. At fixed assumptions, a day changes modeled output by about 4.363 kt; no BF1 load reduction adds about 0.515 Mt. These are conditional sensitivities, not error bars.

## 37. D5 · Assumed production inputs

**Answer — for questions only**

Source: metadata/assumptions.yaml. These bounds are documented scenario choices, not empirical distributions. A01 cites S03/S04 as context, not as confirmation of exact hot-metal rating. A02 assumes a hot-metal interpretation of the reported 2 Mt/year unit figure. Read the provenance notes before interpreting precision. BF1’s 2 Mt/year is an analyst approximation, not half of a proven site total. S03 gives BF2 rating context with ambiguous units; S04 gives aggregate context only. A03–A07 are scenario choices, including the 3% residual, and general scrap documentation does not validate their exact percentages. A08 uses a later 2025 reference, not a verified 2023 BOF nameplate. Direct contextual links appear in G8.

## 38. D6 · Apply the site cap before monthly aggregation

**Answer — for questions only**

The current model's 4 Mt/year site reference is contextualized by a 2025 dossier; exact 2023 BOF capacity is unverified. Higher scenario capacity is a different ceiling, not overproduction beyond its own nameplate. A10 no-change is a structural stress, not equivalent to changing the split date inside the profile. The code checks a binding-cap case as well as the nonbinding central case.

## 39. E1 · Production ranges under different assumptions

**Answer — for questions only**

These ranges answer different scenario questions. Combined extremes span 0.56–2.32 Mt; the retained all-feature timing range is 1.06–1.45 Mt with detailed public experiment tables missing; the separate annual-constrained exercise spans about 1.07–1.37 Mt. None is a confidence interval, prediction-error interval or common probability distribution. Do not pool them into one uncertainty estimate.

## 40. E2 · Mapping optical state to operation raises output by 41%

**Answer — for questions only**

M1 treating optical probability as operation gives about 1.63 Mt and is a diagnostic failure of state interpretation, not an alternative validated estimate. M0 gives about 1.51 Mt without imagery. M1_split gives about 1.16 Mt, conditional on the change-to-load mapping.

## 41. E3 · Production totals by model

**Answer — for questions only**

The graph compares model totals, not measured accuracy. M0 is about 1.51 Mt without imagery, M1 about 1.63 Mt if optical state is treated as operation, and M1_split about 1.16 Mt using the candidate date and assumed loads. The 41% difference compares M1 with the primary scenario; it is not an error against real production. Dots are central outputs and horizontal segments connect modeled low/high totals. They have no assigned probability and are not confidence intervals.

## 42. E4 · BF1’s monthly median SWIR indicator falls 2.5- to 5-fold

**Answer — for questions only**

Monthly medians are descriptive aggregation of usable satellite views, not utilization fractions or monthly throughput measurements.

## 43. E5 · Sensitivity to one input at a time (1/2)

**Answer — for questions only**

Each row changes one input to its low/high bounds while holding the rest central. Production endpoints are independently checked against engineering_months by the scenario test and delivery audit. Low/high refers to input values, not a probability quantile. Timing bounds are the exploratory 12 August–14 September profile. A no-BF1-reduction stress is a separate structural case. The top-five chart is on main slide 11 and the full chart in E7. Table inputs are formatted as percentages or tonnes per year, with readable labels; the underlying values and results are unchanged.

## 44. E6 · Sensitivity to one input at a time (2/2)

**Answer — for questions only**

These are the remaining one-input endpoints under central settings for all other parameters. A zero span for nominal site capacity occurs because that tested range does not constrain the central daily output; it does not show that capacity is irrelevant under every scenario. Reduced availability can make the cap bind. The scenario test checks all 20 endpoints against the engineering model. Table inputs are formatted as percentages or tonnes per year, with readable labels; the underlying values and results are unchanged.

## 45. E7 · Sensitivity to all ten tested inputs

**Answer — for questions only**

The full chart retains all ten tested spans; main slide 11 shows the five largest. BF2 load dominates only within these chosen bounds and this one-at-a-time comparison. The purple date range is an exploratory profile. Bars do not give variance contributions or confidence intervals. More scrap raises modeled charge at fixed hot metal until any site cap binds. E5/E6 retain exact endpoints.

## 46. F1 · Both runs select 5 September with the default mask

**Answer — for questions only**

Same best split under default masks is a reproducibility check across different grids/cloud masks, not independent validation. The fresh supplied-data pipeline is rerun; committed public observations are recounted. Public eight-block p 0.274 is retained from this prior comparison, as its detailed experiment table is absent.

## 47. F2 · Pixel, sensitivity and reproduction checks

**Answer — for questions only**

Pixel QA, sensitivity checks and software reproduction have been checked. The 45 passing tests include accounting/cap tests; the isolated source-copy reproduction matches 11 tables in the same dependency environment. Neither result validates the physical heat source, operating-load mapping, monthly tonnage accuracy or prospective alert performance. The historical backtest and incomplete public experiments retain their reported status. The public series comes from a prior archive run retained in the repository. Recounting committed observations is distinct from reprocessing raw public pixels. The supplied pipeline was rerun in the current audit; public pixels and missing historical experiment tables were not.

## 48. F3 · Limitations and tests to address them

**Answer — for questions only**

Full ranked limitation table retained, complementing the three priorities in the main narrative. In particular: no monthly labels, reflectance is not calibrated temperature, hot-state probability is not operation, and spatial/temporal confounding remains. Remedies are future work. Cross-site tonnage evaluation requires monthly or finer site-level labels matching the evaluation periods, not annual totals alone. Event testing separately needs dated events and representative no-event periods.

## 49. F4 · Supported findings and remaining unknowns

**Answer — for questions only**

A plausible retrospective change and an auditable conditional scenario are defensible. Exact shutdown day, validated monthly tonnes, known absolute error and reliable weekly alerts are not established. Industrial specificity is not established: vegetated controls also shift. A correct accounting model is not a validated mapping from an optical change to a physical furnace state.

## 50. F5 · Reproducing the calculations

**Answer — for questions only**

The supplied-image pipeline was rerun, and the presentation freezes its derived tables and source hashes. The clean source-copy comparison covers 11 tables, not a numerical JSON change-point comparison, and uses the same dependency environment. Public raw-pixel processing, detailed historical windows and full prior public sensitivity experiments were not freshly reproduced. The Quarto renderer uses installed Chrome/Playwright; the editable generators remain in the repository.

## 51. G1 · Annual steel output for the Méditerranée reporting unit

**Answer — for questions only**

The bars are reported annual totals for the Méditerranée unit, not site monthly ground truth. The 2023 2.4 Mt figure comes from the company report. Earlier values use indexed company extracts; 2021 remains an unverified GEM-only figure. The 4.0 Mt/year capacity reference is from 2025 and has an unconfirmed relationship to the exact 2023 capacity and modeled site boundary.

## 52. G2 · Reported furnace stops and restarts

**Answer — for questions only**

December 2022 BF2 idling, April 2023 restart and September 2023 BF1 idling are reported at month precision. The analyst's prior knowledge prevents a blind-validation claim.

## 53. G3 · Annual subtraction: a separate diagnostic

**Answer — for questions only**

This retained appendix illustrates annual-minus-H2 subtraction only. The 1.24 Mt residual is conditional on common reporting boundaries and is neither measured H1 nor an independent H1 estimate. Any H2 choice can be reconciled arithmetically with the annual total by changing this residual, so the diagram cannot validate H2. Main slide 12 shows H1 as not independently estimated. The later assumption-only annual extension has been withdrawn from the main comparison. An imagery-based Jan–Jun extension remains future work; the separate annual-constrained fit is not external validation either. The earlier 1.10–1.24 Mt H1 extrapolation used assumed loads and reported restart context, not satellite-estimated H1 production. Its partly-consistent wording has been removed to avoid implying validation.

## 54. G4 · Methods tried and proposed follow-up tests

**Answer — for questions only**

Separate work actually run on supplied data from retained reports and future sensor ideas. Feature/mask checks and the supplied pipeline were rerun; public tables and historical backtest material are retained with incomplete experiment archives. Night thermal, higher-resolution imagery, Landsat, SAR, arrivals and plumes require their own sampling, process-attribution and held-out tests. EAF/DRI use different industrial mappings. More inputs alone do not validate tonnes. The visible slide calls the historical backtest reported; a preregistration claim has been removed because a substantiating record is not available in this checkout. Coarse night-time thermal footprints may mix the two furnaces, separated by about 249 metres. Furnace-level separation with VIIRS Nightfire or ECOSTRESS has not been demonstrated here; additional heat observations would not directly measure tonnes.

## 55. G5 · Regional context

**Answer — for questions only**

Original map_region.jpg generated by make_maps.py region(). The new main site view uses supplied data and correctly positioned BF1/BF2 callouts; this wider map preserves regional context.

## 56. G6 · Mapped industrial assets

**Answer — for questions only**

Original make_maps.py site_views() image retained, including mapped sinter plant and control areas. Sinter plant naming comes from dated OSM source records, not an independent inference from spectral behaviour. Process attribution remains uncertain.

## 57. G7 · Furnace, plant and control polygons

**Answer — for questions only**

Generated by make_figures.py from the committed footprint/control geometries. Geometry validity is separate from validation of the activity signal or capacity mapping.

## 58. G8 · References

**Answer — for questions only**

Reference numbers are fixed across the deck. Use metadata/sources.csv for dated URLs and reporting-boundary notes. The annual report supplies context, OSM supplies dated geometry/names, and the later industrial dossier supplies a capacity reference. None is a monthly site production label or a validation of the satellite-to-load mapping. The 2021 contextual value remains unverified. The PDF now links directly to the principal documents, plus EUROMETAL aggregate capacity context and the worldsteel scrap factsheet. Printed report pagination is distinguished from PDF viewer indices.
