# Oral rehearsal — about 18 minutes

English speaking draft for the 17 main slides. The checkpoints allow time to point at figures and answer a brief clarification. Rehearse aloud once; shorten the site description or appendix references if you run past 20 minutes. Spend the most time on slides 8–11.

## 1 · Opening · 0:00–0:30

This study asks what Sentinel-2 can tell us about steel production at Fos-sur-Mer between July and December 2023. I will start with the images, explain the activity change they suggest, and then show how I converted that date into a production scenario.

The images constrain activity and timing. The tonnage also requires industrial assumptions.

## 2 · Industrial question · 0:30–1:30

QAIrbon’s customers need production estimates when operators do not publish monthly figures. Here, the plant has two blast furnaces feeding an integrated steelworks.

The study covers July to December 2023. The timeline shows three reported events in order: BF2 was idled in December 2022, restarted in April 2023, and BF1 was idled in September 2023. The reports identify the month of that last event, but not its exact day.

I knew this history. I kept the reported dates out of the primary imagery-only fitting, then used them to assess whether the result was consistent with the reported month. That remains a retrospective comparison. Without monthly site records, I cannot calculate a tonnage error.

## 3 · Site · 1:30–2:15

Fos-sur-Mer is on the Mediterranean coast of southern France. These are two views of the same supplied acquisition: true colour on the left and shortwave infrared on the right.

Very hot materials can stand out in shortwave infrared, which helps us inspect changes around industrial assets. Reflected sunlight and surface properties also affect brightness. We do not directly measure temperature, operating state or tonnage.

Point to BF1 and BF2 in both panels. Their locations come from dated OSM footprints. The SWIR image contains bright features near industrial assets, but a bright pixel can also come from hot material being handled nearby. That is why the extraction zone and local background matter.

## 4 · Image sequence · 2:15–3:10

These are false-colour images: B12 is displayed in red, B11 in green and B8A in blue. The same display scaling applies across dates. These images show three bands; the B12 minus B11 indicator is calculated separately.

Compare the BF1 row with the BF2 row. BF1 has bright features early in the period and is usually darker after early September. BF2 remains intermittently bright.

Point to 14 October. BF1 has a strong event after the candidate change. I kept that observation because it prevents an interpretation in which BF1 becomes permanently optically dark.

These eight dates illustrate the behaviour. The next slide includes every usable observation from the public rerun, so the interpretation does not depend on these examples alone.

## 5 · Full time series · 3:10–4:20

Both panels share the same scale. Each point is a usable satellite view. Filled points contain at least one threshold-defined hot pixel; hollow points do not. I have not connected them because we do not observe what happens between acquisitions.

In this public rerun, BF1’s median falls from 0.096 to 0.014 at the selected split. BF2 remains variable, and its own scan does not prefer an equivalent one-change regime. The shaded month is the reported September event; the dashed line is the candidate fitted from imagery.

The supplied-image run gives different medians, 0.055 and 0.013, and has more usable dates. I keep those runs separate. The isolated October BF1 event remains visible on the full scale.

## 6 · Methodology overview · 4:20–5:00

The workflow combines two information streams. The upper-left block contains the quality-screened Sentinel-2 indicator and its inferred candidate change date. The lower-left block contains assumed capacities, operating loads, scrap, yield and the site ceiling. Both feed the daily calculation in the centre.

They converge in a daily mass balance. The candidate date selects which assumed BF1 load applies each day; it does not estimate the load magnitude. BF2 load stays constant in the central scenario. We cap the combined daily output and aggregate it by month. The six-month total is the 1.16 Mt conditional scenario. Both timing and industrial assumptions affect that total.

I will now explain the indicator, before returning to the temporal test and the industrial calculation.

## 7 · Indicator · 5:00–6:15

Start with the white building footprint. The target extends 40 metres around it. The blue local-background ring extends from 80 to 180 metres, with mapped industrial buildings, water and invalid pixels excluded.

For each accepted view, I average the three largest B12 minus B11 values in the target and subtract the background median. A view needs at least 80% clear target pixels after cloud and pixel-quality screening.

This gives a local radiometric contrast. L2A values can contain reflected sunlight and contributions from hot targets, with atmospheric-processing and seasonal effects. The indicator has no calibration to temperature, operating probability or production rate. Those limits remain even when the extraction code passes its checks.

## 8 · Change detection and controls · 6:15–8:05

The previous slide gives one background-adjusted SWIR contrast per usable acquisition. This slide explains the method for finding an activity change, before looking at the BF1 case study.

First, rank observations to reduce the influence of extreme magnitudes. The graph uses normalized ranks, not the original SWIR amplitude: each of the 57 supplied-run ranks is divided by 57. The earlier raw-value chart uses the separate public rerun.

Second, scan possible before/after splits with at least eight usable observations on each side. Fit the two segment levels on ranks and select the split with the lowest within-segment loss. Third, compare the one-change model with no change using BIC, evaluate block permutations and examine mask/feature sensitivity. Choosing a date is an output of that procedure, not a substitute for these checks.

On BF1, the best-scoring split lies between the 4 and 6 September views. The chart marks their approximate midpoint as 5 September. The BIC gain is 9.2; p-values are 0.056 and 0.122, so significance is not established. Controls also shift. The output is an early-September activity-change candidate, not a confirmed shutdown day.

No event date enters this primary fit, but I knew the reported history, so this is not blind validation. Appendix C7 retains the public hot-pixel and control diagnostics. The next slide uses the candidate date to select between assumed industrial loads.

## 9 · Daily steel calculation · 8:05–9:55

The satellite contributes the early-September candidate timing. The model uses 5 September as a representative switch date; it does not derive the displayed load percentages from the imagery.

Compare the two configurations. Before the switch, BF1 and BF2 are both assigned 75% load, giving about 9,089 tonnes of modeled crude steel per day. After the switch, BF1 is assigned a 3% residual load and BF2 remains at 75%, giving about 4,727 tonnes per day. The residual is a scenario allowance, not a measurement of shutdown production.

Both configurations use the same industrial assumptions: 2 million tonnes of hot-metal capacity per furnace per year, 15% scrap in the total metallic charge, 94% yield and a 3.6-million-tonne annual effective steelshop ceiling. The capacity basis for 2023 is unverified. Loads, scrap and yield are analyst choices; none was calibrated from SWIR.

Combine the hot-metal streams, include scrap, apply yield, then cap daily site output. The central ceiling is about 9,863 tonnes per day, so neither displayed rate binds. Appendix D2 retains the detailed per-furnace conversion. The next slide sums the capped daily values into monthly production scenarios.

## 10 · Monthly trajectory · 9:55–11:10

Sum the capped daily model within each calendar month. BF1 changes from its assumed 75% load to 3%; BF2 stays at 75%. The stacked bars come from those daily calculations. Orange and blue allocate downstream steel equivalents to BF1 and BF2 under the same scrap and yield assumptions. The blast furnaces themselves make hot metal, so these are accounting contributions to the site’s modeled steel total.

July and August each give about 282 thousand tonnes. September includes days before and after the split, giving about 159 thousand. The later months are around 142 to 147 thousand tonnes. Summing the six months gives 1.16 million tonnes.

Month lengths explain the small changes in BF2’s contribution. The large decrease follows from the assumed BF1 load reduction. We still need production records to determine whether that load mapping resembles what happened at the plant.

## 11 · Sensitivity · 11:10–12:50

Start with the BF2 example: 55%, 75% and 90% assumed load give about 0.935, 1.158 and 1.316 Mt, with every other input held central. Then read the five largest spans below in the same way. Each bar joins the low/high-input production outcomes, and the vertical line is the central scenario. These are scenario comparisons, not confidence intervals. All ten factors remain in appendix E7.

BF2 load produces the largest span in this comparison: about 0.935 to 1.316 million tonnes, a difference of roughly 381 thousand tonnes. The timing row gives 1.053 to 1.197 million tonnes, about 144 thousand tonnes apart. Its dates are the project’s exploratory profile endpoints, 12 August and 14 September.

Over these tested ranges, the assumed BF2 load affects tonnage more than the chosen timing range. This comparison does not cover every possible operating scenario. No BF1 reduction throughout the period is a separate structural alternative.

Why 75% for BF2? It is an analyst-chosen central load. The supplied data do not identify absolute utilization. The 55–90% range exposes sensitivity; it is not an observed range or a claim that those bounds contain the truth. Operator records would be needed to justify the central load for this period. None of these bars is a confidence interval. If asked about scrap: at fixed hot metal, a larger scrap share increases total metallic charge and hence modeled steel, until any daily site ceiling binds.

The next comparison places this conditional result in its annual reporting context.

## 12 · Annual context · 12:50–13:50

The two large numbers have different roles. The 2.40 Mt is a published full-year total for the Méditerranée reporting unit. The 1.16 Mt is our modeled July–December site scenario. We have not shown that their boundaries match.

The smaller 1.24 Mt is simply 2.40 minus 1.16, conditional on matching boundaries. It is not an independent first-half estimate. The annual report supplies context, but even exact annual agreement would leave monthly errors unknown. The primary model was not fitted to that annual figure.

Quantity accuracy is one requirement. Monitoring also depends on when usable observations arrive.

## 13 · Observation cadence and detection delay · 13:50–15:05

In the supplied collection, 57 of 73 acquisitions pass QA for both furnaces. The median gap between usable dates is about three days; the maximum is about ten days. The full acquisition timeline remains in appendix A4.

These numbers describe observation availability. Our current retrospective scan separately requires eight usable observations on each side of a change. Collecting eight future views takes about 24.4 days at the observed median. This is collection time, not a measured alert delay, and a different detector could have different requirements.

Weekly indicator review is a proposal with data-age and QA flags. Reliable shutdown-alert latency remains untested. That distinction, together with the missing monthly production records, leads to three validation tasks.

## 14 · Three validation tests · 15:05–16:05

First, test the activity-change detector. The observed BF1 decline and candidate date need independent event logs, non-event periods and matched industrial controls. Measure event recall, false alerts and causal detection delay, accounting for date-label uncertainty.

Second, test the activity-to-load mapping. We currently assume loads, scrap and yield; process measurements are needed to calibrate and test those inputs on held-out data.

Third, measure monthly tonnage error. The 1.16 Mt scenario needs independent monthly site records with matching boundaries. Compare held-out MAE, RMSE and bias against simple baselines.

These are proposed tests. The next slide shows how to keep an entire plant out of calibration and use it for evaluation.

## 15 · Transfer · 16:05–16:55

Follow the two paths. Prepare comparable site inputs, then split by plant. The upper branch calibrates the load mapping and detection rules using training plants, then freezes the method. The lower branch keeps the reserved plant out of fitting.

The production records in this proposed diagram are a requirement, not data we currently have. I would seek independent monthly site production and process records, plus dated event and non-event logs. Without monthly production, I can evaluate documented activity events but cannot measure monthly tonnage errors.

The frozen method and the reserved observations meet only at evaluation. Compare the predictions with independent production and event records: monthly tonnage error, false alerts, event recall and detection delay, with missing-data coverage. With enough plants, repeat the evaluation by leaving one entire plant out each time; every fitted setting stays within that fold’s training plants. This is the proposed test protocol; cross-site performance has not been measured here. EAF and DRI require different indicators and production mappings.

## 16 · Closing · 16:55–17:40

This study produced a quality-screened satellite activity indicator, an analyzed candidate change near BF1, and an auditable daily production model. Under the stated industrial inputs, its July–December scenario totals about 1.16 million tonnes. The sensitivity analysis identifies BF2 load as the largest driver within the tested bounds.

The imagery shows an activity change consistent with the reported September event. Monthly site records are needed to measure tonnage accuracy; event and non-event tests are needed to evaluate alerts.

“Heat can roughly date a furnace change. The tonnes came from assumed loads; the imagery only set the date.”

## 17 · Discussion · 17:40–17:50

Thank you. I can go into the extraction masks, control results, daily calculation or sensitivity assumptions in the appendix.

## Short answers to rehearse

Use the [scientific defense guide](DEFENSE_GUIDE.md) for the six likely objections and follow-up questions. The [French memory sheet](DEFENSE_CHEAT_SHEET.md) summarizes the numbers and limits. Rehearse the ten-minute interview after the main talk.

**Why 75%?** “It is a scenario assumption. The image intensity does not identify absolute load. I vary it between the documented 55% and 90% inputs, and I would use operator records to calibrate it.”

**Is the change significant?** “Not established: the project p-values are 0.056 and 0.122 for the two block lengths, and the controls also change.”

**What does 1.16 Mt measure?** “It is the output of a daily industrial scenario using a satellite-derived candidate date. Its monthly accuracy is unknown.”

**What would you improve first?** “Obtain production and process records, plus event and non-event labels, then measure quantity errors and alert performance on held-out periods and sites.”
