# Rehearsal script

Suggested main-talk allocation: **18:55** for 17 slides. This is a rehearsal plan, not a measured delivery time. It includes pointing and pauses; optional answers and appendix discussion are outside this allocation. Edit `speaker_notes.json`, then run `scripts/assemble_final_deck.py` to regenerate all note files.

Technical follow-ups: [Defense guide](DEFENSE_GUIDE.md). Full slide-by-slide backups: [Presenter notes](presenter_notes.md).

## 1. Opening

*0:00–0:30 (30 s). Visual cue: The site and study period on the cover.*

This study asks what Sentinel-2 can tell us about steel production at Fos-sur-Mer from July to December 2023. I use satellite observations to examine activity changes, then combine candidate timing with stated industrial assumptions to calculate production scenarios. The imagery does not directly measure steel tonnage.

The industrial question starts with the missing monthly production records.

## 2. Estimating steel production without monthly records

*0:30–1:30 (60 s). Visual cue: Read the timeline in date order; distinguish the July–December target window from earlier context.*

QAIrbon needs production estimates when monthly operator figures are unavailable. The site has two blast furnaces feeding an integrated steelworks. BF means blast furnace; BOF is the downstream basic oxygen steelmaking route. The target here is crude steel, although the satellite observes activity around upstream furnaces.

The timeline gives the reported context: BF2 idled in December 2022 and restarted in April 2023; BF1 was reportedly idled in September 2023. These reports give months, not exact event days. I knew that history, but did not supply event dates to the primary image-based fit. This remains a retrospective study. No monthly site production records are available to measure tonnage error.

First, locate the two assets and compare what the satellite sees.

## 3. Two blast furnaces at Fos-sur-Mer

*1:30–2:25 (55 s). Visual cue: Point to BF1 and BF2 in both panels, then the Why SWIR inset.*

Fos-sur-Mer is on the Mediterranean coast of France. These panels show the same supplied acquisition on 8 July: true colour on the left, and a shortwave-infrared false-colour composite on the right. The furnace outlines come from dated OpenStreetMap records.

Very hot materials can stand out in SWIR, which makes these bands useful for inspecting industrial activity. Reflected sunlight and surface properties also affect brightness. The bright features near the mapped furnaces may include hot-material handling. Their presence does not by itself establish furnace operation, temperature or production.

Now compare the same neighbourhoods across acquisition dates.

## 4. Bright SWIR detections at BF1 become rare after early September

*2:25–3:20 (55 s). Visual cue: Show the dates and the October BF1 exception; distinguish the mapped outlines from nearby bright pixels.*

Read each row across the dates: BF1 above, BF2 below. The displayed channels are red B12, green B11 and blue B8A, with fixed scaling across dates. This is a three-band colour composite; the B12 minus B11 indicator is calculated separately.

Bright BF1 detections become less frequent after early September. BF2 remains intermittently bright. The strong BF1 observation on 14 October is retained: BF1 is not permanently optically dark after the candidate change. These eight images illustrate the pattern; they are not the complete observation series.

The next chart includes all usable observations from that public rerun.

## 5. BF1’s SWIR indicator drops; BF2 remains variable

*3:20–4:30 (70 s). Visual cue: Read the shared scale, marker key and October BF1 point before discussing the medians. Start with the public-archive provenance heading. This retained series is not the supplied rank series used on slide 8.*

Both furnace panels use the same scale. Each point is a usable view from the public rerun. Filled points contain at least one threshold-defined hot pixel; hollow points do not. The dashed line is the selected candidate date, while the shaded September month comes from the reported event history.

At this split, BF1's median contrast falls from 0.096 to 0.014. BF2 remains variable, and its own scan prefers no single change. Its median also falls at the BF1 split, so I am not claiming that BF2 is unchanged in every respect. The horizontal segments are sample medians, not a continuous reconstruction.

The supplied-image run has different medians and usable counts. I keep the runs separate; both cover the same acquisition period.

The workflow connects those satellite observations with the industrial assumptions needed for tonnes.

## 6. Combine satellite timing with industrial assumptions

*4:30–5:25 (55 s). Visual cue: Trace both left inputs into the dark central block, then follow the monthly-aggregation arrow.*

There are two inputs on the left. The upper block contains satellite observations and inferred candidate timing. The lower block contains assumed capacities, loads, scrap, yield and the site ceiling.

Both enter the daily industrial calculation. The date selects which assumed BF1 load regime applies; it does not estimate the load percentage. The model converts hot metal to steel, combines the furnaces and applies the daily site cap. Monthly aggregation gives the 1.16 Mt six-month scenario at the right. Both the timing and the industrial assumptions affect that total. Its monthly accuracy is unknown.

The first calculation is the local SWIR indicator.

## 7. Extracting a local SWIR contrast

*5:25–6:35 (70 s). Visual cue: Trace target, ring and exclusions, then the formula and 80% acceptance rule.*

The white polygon is the mapped furnace building. The orange target extends 40 metres beyond it. The blue local-background ring runs from 80 to 180 metres, excluding nearby buildings, water and invalid pixels.

For each accepted date, I average the three largest target B12 minus B11 values and subtract the ring median of that same difference. A target needs at least 80% clear pixels after cloud and pixel-quality screening.

The difference identifies B12 contrast relative to B11; the ring subtraction adjusts for the local background. This is an exploratory radiometric indicator, not a calibrated temperature, operating probability or load measurement. Solar reflection, seasonality, processing effects and nearby hot material can still affect it.

Repeating this extraction produces the series used by the change scan.

## 8. Detecting changes in satellite-derived activity

*6:35–8:20 (105 s). Visual cue: Follow steps 1–3; identify the dots, fitted mean-rank lines and candidate annotation. Then read the smaller case-study and interpretation panels. Identify the supplied dataset and 57 BF1 dates before explaining the scan.*

This slide explains the change-detection method; the BF1 date is its case-study output. First, rank the SWIR values to reduce the influence of extreme magnitudes. The chart shows the 57 supplied-run ranks divided by 57, not the original SWIR amplitude. The earlier raw-value plot used the separate public rerun.

Second, scan possible before/after splits, requiring at least eight usable observations on each side. Fit the two mean rank levels and choose the split with the lowest within-segment squared loss. Third, compare that model with no change using BIC, run block permutations and examine mask/feature sensitivity.

For BF1, the leading split lies between the 4 and 6 September acquisitions. The graph marks 5 September as a representative midpoint, not an observed shutdown time. The BIC gain is 9.2; p-values are 0.056 and 0.122 with four- and eight-view blocks. Statistical significance is not established, and controls also show changes. No event date entered this fit, but the known history prevents a blind-validation claim.

The next model uses the candidate calendar date to select between assumed loads.

## 9. From a candidate change to two assumed production regimes

*8:20–10:00 (100 s). Visual cue: Compare BF1 and BF2 across the two panels before reading their shared assumptions and the secondary equation.*

The date from the previous analysis selects a model regime; it does not supply the load percentages. The model uses 5 September as its representative switch date.

Before it, BF1 and BF2 are both assigned 75% load, giving about 9,089 tonnes of modeled crude steel per day. After it, BF1 receives a 3% residual allowance and BF2 remains at 75%, giving about 4,727 tonnes per day. The residual is a scenario convention, not observed shutdown production.

Both cases use 2.0 Mt of hot-metal capacity per furnace per year, 15% scrap in total metallic charge and 94% yield. The exact 2023 capacity basis is unverified. Loads and conversion factors are analyst assumptions, not values calibrated from SWIR.

Combine the hot-metal streams, include scrap, apply yield, then cap daily site steel output. The effective ceiling is 3.6 Mt/year, about 9,863 tonnes per day; neither displayed central rate reaches it.

Sum those capped daily rates within each calendar month.

## 10. July–December 2023: six monthly steel estimates

*10:00–11:25 (85 s). Visual cue: Read the September annotation, monthly totals and the six-month total. Keep the contribution colours consistent with slide 9.*

These monthly bars sum the daily model from slide 9. Orange and blue allocate downstream steel equivalents to the two hot-metal sources; blast furnaces themselves make hot metal, not separate streams of crude steel.

July and August each give about 282 kt. September is a mixed month: four days use the before-switch regime and 26 use the residual BF1 regime, giving about 159 kt. October to December are about 142–147 kt.

BF2 remains at the assumed 75% load throughout. Its contribution changes between 136 and 141 kt because the months have 30 or 31 days, not because imagery estimated different loads. Summing the six months gives 1.16 Mt, with about 321 kt attributed to BF1 and 836 kt to BF2. These are conditional model outputs.

Now vary the assumptions to see which inputs change that total most.

## 11. BF2 load has the largest effect within the tested ranges

*11:25–13:10 (105 s). Visual cue: Read one example before comparing bar lengths; distinguish low/high input values from their production endpoints.*

Start with the BF2 example. Holding all other inputs central, changing assumed load from 55% to 75% to 90% gives about 0.935, 1.158 and 1.316 Mt. The full low-to-high span is 381 kt.

Read the five bars below the same way: vary one input between its documented bounds and keep all others fixed. Endpoints are modeled production totals; the vertical line is the central 1.16 Mt scenario. These are not confidence intervals.

BF2 load has the largest effect within these tested ranges. Varying the candidate date between 12 August and 14 September gives 1.053–1.197 Mt, a span of about 144 kt. Those dates are an exploratory profile, not validated event-date bounds. The ranking depends on the selected ranges.

The remaining factors and complete tornado are in E7, with exact endpoint tables in E5/E6. A scenario with no BF1 reduction at all is a separate structural stress, outside this timing row.

The annual report provides an external comparison, with an important boundary qualification.

## 12. Annual reporting cannot validate the H2 estimate

*13:10–14:10 (60 s). Visual cue: Read the reported full-year total at left. Follow the equal-duration calendar at right: Jan–Jun is unknown; Jul–Dec has the six-month conditional total. Widths encode months, not tonnes. End at the warm-coloured conclusion: independent H1 output is missing.*

The company reports 2.40 million tonnes for the full year 2023, at Méditerranée reporting-unit level. Our modeled site and that reporting unit have not been shown to have identical boundaries.

The calendar on the right shows the scope of this study. January–June has no independent satellite production estimate in the main analysis. July–December has six monthly model scenarios totaling about 1.16 million tonnes.

Subtracting that scenario from the annual total only creates a residual; it cannot tell us whether the second-half scenario is correct. An assumed first-half load scenario would also depend on unverified industrial inputs.

A useful next step is to analyze the January–June archive with assumptions fixed before annual comparison. Even agreement over a full year would not establish monthly accuracy.

Monitoring also depends on when usable observations arrive.

## 13. Usable satellite views arrive unevenly

*14:10–15:25 (75 s). Visual cue: Read acquired ticks, the two furnace QA rows and the joint-pass row. Point to the ten-day October gap, then the collection-time statement below.*

The calendar shows why acquisition frequency alone is not enough. Each vertical tick is an acquired image. Coloured dots pass the pixel quality checks for each furnace; the bottom row keeps dates usable for both. Crosses and squares are rejected or missing observations, not inactive furnaces.

Of 73 supplied acquisitions, 57 are jointly usable. Their median gap is three days, but the October gap reaches ten days. Monthly usable counts also fall from thirteen in July to seven in November. These describe this collection, not guaranteed future coverage.

The retrospective scan needs eight usable observations on each side. Collecting eight future views takes a median 24.4 days at eligible starts, about 3.5 weeks. That is collection time, not measured alert delay. Weekly review remains a proposal.

To judge performance, we need independent records for three separate questions.

## 14. What would tell us whether the estimates are right?

*15:25–16:35 (70 s). Visual cue: Read one row at a time from question to records to check. Finish with the sentence stating that tonnage error is unknown.*

The table asks what would make each part of this study testable.

First: did activity really change? Compare detected changes with dated furnace events and periods when nothing happened. Count missed events and false alerts, and measure delay using a causal replay. Matched industrial controls help check specificity.

Second: are our assumed loads realistic? Compare them with measured furnace output, scrap and yield. Any calibrated activity-to-load mapping must then work on separate data. SWIR may not identify every industrial input.

Third: how far are the tonnes from reality? Compare estimated and independently reported monthly steel for the same site boundary. Calculate absolute errors and signed bias against simple baselines. Without those monthly records, the error on our 1.16 Mt scenario remains unknown. These checks are proposed work.

The next diagram reserves a whole plant for that evaluation.

## 15. How to test the method at another BF–BOF plant

*16:35–17:55 (80 s). Visual cue: Trace training through the freeze block, then the independent lower test branch into evaluation.*

Follow the two paths. Prepare comparable BF–BOF site inputs, then reserve the evaluation plant before fitting anything. The upper branch uses training plants to calibrate loads and seasonal/control rules, then freezes thresholds, features and model settings. The lower branch keeps the reserved plant's outcomes out of calibration.

The frozen method and the held-out observations meet at evaluation. Compare scenarios and alerts with independent records: monthly tonnage error, false alerts, event recall, delay and missing-data coverage.

The required production records are not currently available. Without them, evaluate documented events and labeled non-event periods, but do not report monthly tonnage error. With enough plants, repeat the procedure leaving one plant out each time, fitting settings only on the other plants. This diagram is a proposed protocol, not measured cross-site performance.

The conclusion brings together the work completed and the next test.

## 16. Satellite activity and a conditional 1.16 Mt steel scenario

*17:55–18:45 (50 s). Visual cue: Read the three contribution/validation lines; retain the user-requested closing quotation with its qualification.*

This study produced a quality-screened satellite activity indicator, an analyzed BF1 change candidate and a daily industrial model with traceable assumptions. Under those inputs, the six-month scenario totals about 1.16 Mt. Sensitivity tests identify BF2 load as the largest driver within the tested ranges.

The activity change is consistent with the reported September month. Monthly site records and independent event tests are needed to measure quantity and alert performance. The closing line refers to a candidate date, not a confirmed shutdown day.

“Heat can roughly date a furnace change. The tonnes came from assumed loads; the imagery only set the date.”

I can open the technical appendix for questions.

## 17. Discussion

*18:45–18:55 (10 s). Visual cue: Use the appendix, references and reproducibility links as needed.*

Thank you. I can go into the radiometry, change scan, industrial assumptions, sensitivity analysis or validation plan.

## Short answers

### Why 75% BF2 load?

It is an analyst scenario input, not a value calibrated from SWIR. The 55–90% range tests sensitivity. Operator records are needed to estimate actual utilization.

### Is the BF1 change statistically established?

No. Supplied-run p-values are 0.056/0.122 for four/eight-view blocks; masks, features and changing controls remain unresolved.

### What is the 5 September date?

A representative midpoint of the 4–6 September acquisition bracket, used as the model calendar switch; not a confirmed shutdown day.

### What does 1.16 Mt measure?

It is the conditional output of the daily industrial scenario. Monthly accuracy cannot be measured without independent site production records.

### What would you do next?

Obtain production/process records and dated event/non-event labels, freeze calibration on training plants, and evaluate quantity errors and causal alerts on held-out sites.
