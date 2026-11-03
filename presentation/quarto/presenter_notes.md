# Presenter notes

Main investigation: 17 slides, followed by themed appendices. All timings are suggestions.

## 1.  {.final-main .opening-cover .remote-cover background-color="#14213D" background-image="figures/cover_swir.png" background-size="auto 130%" background-position="right center" background-repeat="no-repeat"}

Opening · 25 seconds. This is a feasibility study for QAIrbon's steel-production monitoring objective. We first inspect the satellite observations, then ask how far it supports a production estimate. The central tonnage is conditional on industrial assumptions, not a measured result.

The background is a real supplied Sentinel-2 acquisition, data/20230708T102601, B12/B11/B8A with fixed display stretches, projected to UTM31N at 20 m. The gradient and orange glow are decorative; this is not a temperature map. Source: supplied Copernicus Sentinel-2 L2A data.

Transition: explain the missing industrial information.

## 2. Estimating steel production without monthly records {.final-main}

Challenge · 60 seconds. State the customer's production-estimation objective and the three related questions: frequency, limitations, transferability. The six-month target is crude steel, whereas the observable assets are upstream blast furnaces.

The analyst knew the reported history. Event dates were not supplied to the imagery-only split fitting, but this is still a retrospective investigation, not a blind test. Reports identify months rather than an exact day. No site-level monthly labels means that a visually convincing change does not establish a production error metric.

Transition: locate the two assets that the satellite can observe.

## 3. Two blast furnaces at Fos-sur-Mer {.final-main}

Study area · 45 seconds. Locate Fos-sur-Mer on the Mediterranean coast. On the two images, show the footprint of BF1 and BF2; labels point to the actual dated OSM footprints, not inferred hot spots. B11 and B12 have native 20 m resolution; visible bands are resampled for display.

The right panel uses B12/B11/B8A false colour. Explain the new inset: very hot materials can stand out in SWIR, but reflected sunlight and surface properties also affect brightness. These images do not directly measure temperature, furnace operating state or tonnes. Bright features can include hot-material handling near furnaces and the steelshop. A nearby bright target does not uniquely identify furnace operation or steel throughput. Scale bars use projected metre coordinates. Source imagery is the supplied 8 July scene; the original public-archive site maps remain in Appendix G.

Transition: inspect the same targets across time.

## 4. Bright SWIR detections at BF1 become rare after early September {.final-main}

Image sequence · 50 seconds. Read dates across the original sequence and compare BF1 with BF2. Preserve all eight original dates, including the inconvenient October BF1 event; these examples illustrate the behaviour and are not the complete sample. The next slide shows all usable observations.

The displayed RGB channels are red = B12, green = B11, blue = B8A. All three bands use the 20 m B12 display grid. Fixed per-channel upper display limits are 0.55, 0.45 and 0.40, clipped identically across dates. The colour images are not a B12−B11 difference map. The numerical indicator on the following slides is calculated separately from the bands.

These chips come from the earlier public-archive rendering in make_maps.py, not newly recoloured project-run scenes. A fixed stretch supports comparison, but this is hot-target-related radiometric behaviour, not temperature or tonnes. Brightness near the ROI can lie outside the furnace extraction zone.

Transition: replace selected images with the full observation series.

## 5. BF1’s SWIR indicator drops; BF2 remains variable {.final-main}

Observed series · 65 seconds. Explain the shared scale before interpreting the scatter. Filled circles contain at least one threshold-defined hot pixel; hollow circles do not. The dashed date is the selected candidate, while the shaded month is an external report. Horizontal segments are sample medians, not a fitted continuous signal.

The public-rerun chart shows BF1 median 0.096 to 0.014, BF2 0.301 to 0.205 at the BF1 split. BF2 still has substantial scatter and a lower median; no equivalent one-change regime is preferred by its own model. The original supplied-image run has 57 joint dates and BF1 medians 0.055 to 0.013. Do not pool these runs. October 14 is a strong isolated BF1 value with six hot pixels and substantial scene cloud; it prevents a claim that BF1 is always optically dark after September.

Transition: explain exactly what was measured.

## 6. Combine satellite timing with industrial assumptions {.final-main .method-overview}

Methodology overview · 40 seconds. Start with the two inputs on the left. The upper block contains measured Sentinel-2 radiometry and the candidate change timing inferred from its SWIR series. The date near 5 September remains uncertain; sensitivity to masks and features and the control results prevent a validated shutdown claim.

The lower block contains assumed capacities, operating loads, scrap, yield and the daily site ceiling. BF1 has before/after load regimes; BF2 load stays constant in the central scenario. These loads were not estimated from the satellite signal.

Follow both connections into the central daily calculation. The candidate date selects BF1's assumed load regime. The model converts hot metal into charge including scrap, applies metallic yield, combines furnace contributions and caps site output each day. Monthly aggregation gives the six-month total of 1.16 Mt at the right. Both timing and industrial assumptions affect this conditional result. Monthly production accuracy is unknown.

Transition: explain how the SWIR indicator is extracted.

## 7. Extracting a local SWIR contrast {.final-main}

Indicator construction · 65 seconds. Start at the white dated OSM footprint. The orange target extends 40 m beyond it. The local reference is an 80–180 m ring, with neighbouring building exclusions, water and invalid/cloudy pixels removed. We average the three largest target B12−B11 values and subtract the ring median. Subtracting the ring median reduces a shared background offset. Seasonal changes and nearby heat sources can still affect the result.

The masks shown are calculated on the supplied reference grid, then reprojected only for this display. On this clear scene BF1 has 40/40 and BF2 43/43 clear target pixels. Original public-grid masks in the appendix have 44 and 46 target pixels; grid differences explain why they are not interchangeable. The 80% threshold is checked per target, not from the scene-wide cloud percentage alone.

L2A products express surface reflectance; hot-target emission can contaminate reflectance-like values. No radiometric calibration turns this indicator into physical temperature or load. Transition: collect one indicator value per usable date, then scan the series for a change.

## 8. Detecting changes in satellite-derived activity {.final-main}

Change-detection method · 75 seconds. Explain the reusable procedure before its BF1 result. The purpose is to identify activity changes without supplying an event date to the fit, not to recover a known shutdown date. The analyst knew the reported history, so this remains retrospective rather than blind validation.

Connect this slide to the previous extraction: each usable acquisition supplies one background-adjusted SWIR contrast. The chart uses the supplied-image BF1 series only, 57 observations. Slide 5 showed the public-run radiometric series; the two runs and their values remain separate.

Slide 5 displays the original radiometric contrast; this chart displays normalized ranks. The temporal model ranks the 57 supplied-run contrasts from low to high, then divides the average ranks by 57. Values range from 1/57 to 1 when ranks are untied. This limits the influence of extreme magnitudes, but removes information about absolute SWIR amplitude. Each dot shows the rank of one observation, not its temperature or production. Horizontal lines are the fitted mean ranks on each side of the candidate. The model scans admissible splits, with at least eight usable observations per side, and minimizes the within-segment squared loss on the ranks. It then compares the one-change model against no change using BIC, assesses the scan with block permutations, and checks sensitivity to masks/features. These checks determine how far a candidate can be interpreted; selecting a date alone does not validate an industrial event. The method does not infer operating load.

For the BF1 case study, the leading split lies between the 4 and 6 September acquisitions. The chart marks 5 September as a representative midpoint, not an observed shutdown time. Delta BIC is 9.2, while block-permutation p-values .056 and .122 do not establish significance. Controls also change, and feature/mask choices move the candidate. All public hot-pixel counts and control statistics remain in Appendix C7; these descriptive comparisons are not independent validation.

Transition: carry the candidate date into the industrial model to select between assumed before/after BF1 loads.

## 9. From a candidate change to two assumed production regimes {.final-main}

Industrial scenario · 80 seconds. Start with the switch at the top. Slide 8 suggests an early-September activity change bracketed by the 4 and 6 September acquisitions. The model uses 5 September as the representative switch date. The satellite does not estimate the operating loads shown here.

Compare the two panels. Before the switch, the scenario assigns 75% load to both furnaces. After it, BF1 receives a 3% residual allowance while BF2 stays at 75%. These configurations give 9,089 and 4,727 modeled tonnes of crude steel per day, respectively. The 3% residual is a modeling convention, not observed output from an idled furnace.

Read the common assumptions below: 2.0 Mt/year per BF on an assumed hot-metal basis, 15% scrap as a share of total metallic charge, 94% metallic yield, and a 3.6 Mt/year effective site ceiling from 4.0 Mt/year times 90% availability. Exact 2023 capacities and the reported BF2 capacity basis remain unverified. These inputs come from the industrial references and the analyst's scenario file, not radiometric calibration.

The equation combines both hot-metal streams, divides by one minus the scrap share, applies yield, and caps total site steel each day. The central cap is 9,863 t/day, above both displayed rates, so neither is capped. Appendix D2 retains the per-furnace 4,110 → 4,835 → 4,545 t/day conversion. Furnace-specific steel equivalents are accounting allocations rather than measured separate steel streams.

Transition: aggregate the capped daily values into monthly scenarios and the six-month total.

## 10. From daily load scenarios to monthly steel totals {.final-main}

Production trajectory · 60 seconds. Read the total above each bar, then explain the split of the two colours. BF2 has slightly different monthly contributions because months have different lengths. September includes four days before the midpoint split and the remaining days at BF1's residual allowance; the continuous daily integration matches the existing model.

The exact H2 result is 1,157,631.587 tonnes, rounded to 1.16 Mt. Orange and blue are steel-equivalent contributions by hot-metal source; the common scrap/yield is attributed pro rata. Where a daily site cap binds, both contributions are reduced by the same factor, preserving the total. No cap binds for central inputs. These components are not separately metered steel streams. Transition: test the assumptions driving this number.

## 11. BF2 load has the largest effect within the tested ranges {.final-main}

Sensitivity · 65 seconds. Each horizontal span recomputes H2 production at documented low and high values of one parameter. The vertical line is the 1.16 Mt central result. BF2 load matters most in this particular one-at-a-time comparison because BF2 contributes throughout the period. Scrap share and capacity also matter. The site nominal ceiling has no effect within its own tested bounds while other inputs remain central; lower availability does bind.

Purple varies the candidate date only, between 12 August and 14 September from the project's exploratory rank-split profile. These are not validated date bounds or a confidence interval. The original all-feature 1.06–1.45 Mt range, combined extremes 0.56–2.32 Mt and annual-fit 1.07–1.37 Mt answer different questions and remain in the appendix. The no-BF1-reduction stress changes the operating scenario itself. Its effect can exceed any single industrial row. Transition: place the conditional scenario in its annual reporting context.

## 12. Comparing the scenario with annual reporting {.final-main}

Annual comparison · 55 seconds. There are two different quantities at the top: a published full-year reporting-unit total and our modeled six-month site scenario. Their reporting boundaries have not been shown to match. The comparison therefore supplies context, not a verified reconciliation.

The smaller residual is just 2.40 minus the rounded 1.16: approximately 1.24 Mt for January–June, conditional on common boundaries. It is not an independent H1 estimate. Even an exact annual match could hide large monthly errors. The primary model was not fitted to the annual total; the annual-constrained experiment is separate.

The later 4.0 Mt/year capacity reference dates from 2025, not a verified exact 2023 rating. Those source details remain in Appendix G3. Transition: quantity accuracy is one requirement; monitoring also depends on when usable observations arrive.

## 13. Observation availability and detection delay {.final-main}

Monitoring cadence · 65 seconds. After the annual comparison, introduce the second operational question: whether usable observations arrive often enough for activity monitoring. Read only the three availability figures first. Of 73 supplied acquisitions, 57 pass joint furnace QA; usable gaps have a median of 3.007 days and a maximum of 10.001 days. These describe this collection, not guaranteed future coverage. The complete timeline is in Appendix A4.

Now separate data availability from detection. Our offline single-change scan requires at least eight observations on each side of a split. Eight future views take a median 24.4 days among eligible starts, about 3.5 weeks. This is collection time, not a measured alert latency. Other causal detectors could have different requirements; their false alerts, missed events and delays would need testing.

Weekly indicator review is a proposal with data-age/QA flags, not a validated weekly shutdown-alert service. Transition: the uncertainty in quantity and the untested alert behaviour lead to three separate validation tests.

## 14. Testing activity detection, load assumptions and monthly output {.final-main}

Validation plan · 60 seconds. Link each test to the preceding results. First, the SWIR decline and candidate date require independent event/non-event logs and matched controls; evaluate event recall, false alerts and causal detection delay. Month-only event labels constrain date accuracy and delay claims.

Second, the load assumptions require production/process measurements to test whether activity can identify utilization and other industrial inputs. A fitted mapping is not automatically transferable; evaluate it on held-out periods and sites. Scrap and metallic yield may need independent process records rather than inference from SWIR alone.

Third, the 1.16 Mt scenario requires independent monthly production records with matching reporting boundaries. Compare held-out MAE, RMSE and bias with transparent baselines. These are three different validation questions, not results already established by the code checks. Transition: the next slide shows how to reserve an entire plant for that evaluation.

## 15. How to test the method at another BF–BOF plant {.final-main}

Transfer test · 60 seconds. Follow the data paths. Comparable BF–BOF site inputs are prepared with dated assets, verified capacity units, consistent pixel QA and independent production/process records. Reserve the test plant before fitting any model settings.

The upper branch uses training plants to calibrate operating-load mappings and choose seasonal/control rules. Freeze thresholds, features and model settings before evaluation. The lower branch keeps the reserved plant out of that fitting. Its observations and outcome records enter only the final test.

Both paths converge at evaluation: apply the frozen method to the unseen plant, then compare its scenarios and alerts with independent records. Access to such site-level production records is a prerequisite, not an available asset in this study. Seek monthly crude-steel and hot-metal totals, scrap/process records and dated event/non-event logs from operators or independently documented site-level reports with matching boundaries. Without monthly production, restrict the evaluation to documented events and labeled non-event periods; no monthly tonnage-error claim is possible. With enough plants, repeat the procedure leaving one entire plant out each time, fitting all settings only on the other plants. Report monthly tonnage errors, event recall, false alerts and detection delay, with missing-data coverage and uncertainty. This diagram describes a proposed protocol, not cross-site performance already established here. Reusable code still needs site-specific scientific checks. EAF and DRI require distinct observables and production mappings.

Transition: return to the observed BF1 change and the conditional steel scenario.

## 16. Satellite activity and a conditional 1.16 Mt steel scenario {.final-main}

Conclusions · 45 seconds. Start with the contributions. We extracted a quality-screened SWIR activity indicator, analyzed a candidate BF1 change and built a daily industrial calculation whose inputs and monthly totals can be audited. The 1.16 Mt result is conditional on those inputs; the sensitivity analysis identifies where further industrial information would most affect this scenario.

The candidate change is consistent with the reported September event at month-level precision. It is not a validated shutdown day. Independent monthly site records are needed to measure production accuracy, and separate event/non-event tests are needed to evaluate alerts.

The retained closing sentence has the same scope: imagery suggests the candidate timing; assumed loads determine the modeled rates. Timing also affects the total by selecting how long each assumed regime applies.

## 17.  {.final-main .dark .discussion-cover background-color="#14213D"}

Discussion. Keep the technical appendix available for questions on radiometry, control behaviour, daily capping, uncertainty and reprocessing. Use the links to open the references or reproduction commands.

## 18. Technical appendices {#appendix-index .final-appendix visibility="uncounted"}

Navigate by question. The 17-slide main investigation ends before this page. All original scientific plots and the archived 39-slide source remain available; supporting plots are organized once by subject.

## 19. A1 · Data sources {#appendix-a .final-appendix visibility="uncounted"}

Sources. Supplied imagery anchors the original run. Public L2A reprocessing and source documents provide separate observations and reported context. OSM identifies mapped buildings, not process activity or annual capacity. Preserve distinctions between reported values and analyst assumptions.

## 20. A2 · 73 acquisitions before pixel screening {#appendix-a-acquisitions .final-appendix visibility="uncounted"}

It summarizes scene cloud cover, which differs from target-pixel QA. The new main timeline uses the supplied-image QA table to determine accepted dates.

## 21. A3 · 57 dates pass both furnace QA checks {#appendix-a-coverage .final-appendix visibility="uncounted"}

Joint usable dates are 57 of 73, distributed 13/10/10/9/7/8 across months. A rejected target observation does not imply the furnace was off.

## 22. A4 · Acquisition QA and offline collection time {#appendix-a-frequency .final-appendix visibility="uncounted"}

Acquisitions average about 2.5 days apart across 73 scenes in 184 days; joint usable views have a median gap about three days. The original weekly indicator and monthly scenario proposals remain unvalidated. Extra Landsat SWIR views and causal detectors are future tests, not demonstrated latency improvements. Eight future views take a median 24.4 days among eligible uncensored starts. Historical gaps up to 22 days are retained reported results.

## 23. B1 · Hot surfaces stand out in shortwave infrared {#appendix-b .final-appendix visibility="uncounted"}

SWIR physics. Original illustrative blackbody curves are retained. They are not a temperature inversion of these scenes: emissivity, subpixel area, reflected solar flux, atmospheric corrections and possible saturation remain unresolved. Band reflectance ratios differ from radiance ratios. TransitionZero [7] supplies prior motivation, not site-level validation.

## 24. B2 · Furnace targets and local background rings {#appendix-b-masks .final-appendix visibility="uncounted"}

Original mask visual retained on its original public display grid, with BF1 44 and BF2 46 target pixels. The supplied reference grid used by the fresh main-slide visual has 40 and 43 pixels. Do not swap counts across grids. Footprints are dated OSM; target extension is 40 m and background is 80–180 m with exclusions.

## 25. B3 · Extracting the SWIR indicator {#appendix-b-extraction .final-appendix visibility="uncounted"}

Continuous bands are aligned to B12; categorical masks use nearest-neighbour resampling. Screen target pixels and local background before extracting the top-three contrast. The acceptance threshold applies to clear target coverage, not just scene metadata.

## 26. C1 · SWIR indicators, controls and HMM {#appendix-c .final-appendix visibility="uncounted"}

Original public-rerun optical diagnostics retained, including vegetated controls and the HMM diagnostic. The near-one hot-state probability does not track known production regimes and must not be relabeled as calibrated furnace operation. Control shifts constrain specificity.

## 27. C2 · BF1 has the largest observed decline {#appendix-c-original-series .final-appendix visibility="uncounted"}

Original simplified BF1/BF2 public-rerun series retained unchanged for provenance. The new main plot adds consistent scales, explicit run identifiers, before/after medians and the October exception. Neither plot is an independently calibrated production measurement.

## 28. C3 · BF1 change candidate and statistical support {#appendix-c-statistics .final-appendix visibility="uncounted"}

Candidate approximately 5 September; medians 0.055 to 0.013; delta BIC 9.2; p 0.056 and 0.122 for four/eight-view blocks. Features and masks move dates, and the analyst knew the reported history. Formal significance is not established.

## 29. C4 · Scanning for one activity change {#appendix-c-rank-scan .final-appendix visibility="uncounted"}

Ranking reduces the influence of outliers. Candidate selection scans admissible dates with at least eight views each side. Block permutations preserve some serial structure but do not resolve all multiple-feature or control-selection questions.

## 30. C5 · Rank-based change scan and optical-state HMM {#appendix-c-temporal .final-appendix visibility="uncounted"}

Both temporal models are retained for comparison. The two-state HMM is a diagnostic of optical appearance and is not calibrated to operational states. Primary tonnage uses the candidate split plus industrial scenarios, not HMM probabilities.

## 31. C6 · Reported BF2 backtest results {#appendix-c-backtest .final-appendix visibility="uncounted"}

Reported historical backtest retained, not independently rerun: detailed W1/W2 result tables and full historical inputs are absent. BF2 decline candidate 14 December 2022 has delta BIC 21, p 0.014; restart candidate 5 April 2023 has delta BIC 5.6, p 0.19. Reports establish months, not exact days; search windows constrain dates. Controls also flag changes (3/4 vegetated, 3/8 all non-event controls). This is neither blind validation nor tonnage validation.

## 32. C7 · Timing depends on the variable and spatial mask {#appendix-c-sensitivity .final-appendix visibility="uncounted"}

Avoid choosing the mask or spectral variable solely because its split agrees with the documented event. The public sensitivity experiments are retained because their full underlying experiment tables are not archived; project sensitivity is rerun and frozen. The tornado uses the project profile endpoints for timing.

## 33. D1 · Method overview {#appendix-d .final-appendix visibility="uncounted"}

Imagery supplies an exploratory activity-transition date; capacity, utilization, yield, scrap and site availability determine the conditional tonnage. No monthly labels calibrate this result.

## 34. D2 · From assumed load to daily steel output {#appendix-d-daily .final-appendix visibility="uncounted"}

Site ceiling applies after combining both furnaces and before monthly aggregation. BF1 residual load is assumed, not a measurement of an idled furnace producing 3% of nominal output.

## 35. D3 · Daily rates and monthly production scenarios {#appendix-d-monthly .final-appendix visibility="uncounted"}

Exact daily integration uses the candidate time; shown day counts are rounded for explanation. The new contribution chart reconciles with engineering_months to numerical tolerance and uses a proportional allocation if the site ceiling binds.

## 36. D4 · Production under the assumed BF1 load change {#appendix-d-original-production .final-appendix visibility="uncounted"}

The 0.56–2.32 Mt span combines parameter and structural choices and has no probability interpretation. Do not call its envelope a confidence interval.

## 37. D5 · Assumed production inputs {#appendix-d-assumptions .final-appendix visibility="uncounted"}

Source: metadata/assumptions.yaml. These bounds are documented scenario choices, not empirical distributions. A01 cites S03/S04 as context, not as confirmation of exact hot-metal rating. A02 assumes a hot-metal interpretation of the reported 2 Mt/year unit figure. Read the provenance notes before interpreting precision.

## 38. D6 · Apply the site cap before monthly aggregation {#appendix-d-ceiling .final-appendix visibility="uncounted"}

The current model's 4 Mt/year site reference is contextualized by a 2025 dossier; exact 2023 BOF capacity is unverified. Higher scenario capacity is a different ceiling, not overproduction beyond its own nameplate. A10 no-change is a structural stress, not equivalent to changing the split date inside the profile. The code checks a binding-cap case as well as the nonbinding central case.

## 39. E1 · Production ranges under different assumptions {#appendix-e .final-appendix visibility="uncounted"}

Three different uncertainty summaries retained unchanged. Combined scenario extremes are 0.56–2.32 Mt. All-feature date sensitivity 1.06–1.45 Mt is retained from prior results, with its full public sensitivity table absent. Conditional annual-fit range 1.07–1.37 Mt uses annual information separately. None is a confidence interval.

## 40. E2 · Mapping optical state to operation raises output by 41% {#appendix-e-models .final-appendix visibility="uncounted"}

M1 treating optical probability as operation gives about 1.63 Mt and is a diagnostic failure of state interpretation, not an alternative validated estimate. M0 gives about 1.51 Mt without imagery. M1_split gives about 1.16 Mt, conditional on the change-to-load mapping.

## 41. E3 · Production totals by model {#appendix-e-original-totals .final-appendix visibility="uncounted"}

Generated by make_figures.py from outputs/model_comparison.csv. Model totals do not establish an accuracy ranking without ground truth. M1's optical-state interpretation overstates sustained production relative to the assumed BF1 reduction scenario.

## 42. E4 · BF1’s monthly median SWIR indicator falls 2.5- to 5-fold {#appendix-e-monthly-swir .final-appendix visibility="uncounted"}

Monthly medians are descriptive aggregation of usable satellite views, not utilization fractions or monthly throughput measurements.

## 43. E5 · Sensitivity to one input at a time (1/2) {#appendix-e-oat-1 .final-appendix visibility="uncounted"}

Endpoint values come from the same daily engineering model, not linear scaling. See the CSV for parameter IDs, source IDs, exact bounds and exact outputs. Low/high refers to the input value; the timing row can reverse the direction of production change. Unit tests independently recompute every row against engineering_months. The no-reduction structural stress is outside the timing row.

## 44. E6 · Sensitivity to one input at a time (2/2) {#appendix-e-oat-2 .final-appendix visibility="uncounted"}

Endpoint values come from the same daily engineering model, not linear scaling. See the CSV for parameter IDs, source IDs, exact bounds and exact outputs. Low/high refers to the input value; the timing row can reverse the direction of production change. Unit tests independently recompute every row against engineering_months. The no-reduction structural stress is outside the timing row.

## 45. E7 · Sensitivity to all ten tested inputs {#appendix-e-tornado .final-appendix visibility="uncounted"}

Full sensitivity chart retained. Main slide 11 shows its five largest spans; E5 and E6 list all endpoints. BF2 utilization has the largest span only within these tested bounds. Scrap increases modeled steel at fixed hot metal because metallic charge is hot metal divided by one minus the scrap share; a binding site cap can limit that effect.

## 46. F1 · Both runs select 5 September with the default mask {#appendix-f .final-appendix visibility="uncounted"}

Same best split under default masks is a reproducibility check across different grids/cloud masks, not independent validation. The fresh supplied-data pipeline is rerun; committed public observations are recounted. Public eight-block p 0.274 is retained from this prior comparison, as its detailed experiment table is absent.

## 47. F2 · Pixel, sensitivity and reproduction checks {#appendix-f-qa .final-appendix visibility="uncounted"}

Full technical quality-assurance material retained. Passing pixel QA or code tests does not validate the production mapping. Numerical reproduction is distinct from observation physics, statistical specificity and external industrial accuracy.

## 48. F3 · Limitations and tests to address them {#appendix-f-limitations .final-appendix visibility="uncounted"}

Full ranked limitation table retained, complementing the three priorities in the main narrative. In particular: no monthly labels, reflectance is not calibrated temperature, hot-state probability is not operation, and spatial/temporal confounding remains. Remedies are future work.

## 49. F4 · Supported findings and remaining unknowns {#appendix-f-claims .final-appendix visibility="uncounted"}

A plausible retrospective change and an auditable conditional scenario are defensible. Exact shutdown day, validated monthly tonnes, known absolute error and reliable weekly alerts are not established.

## 50. F5 · Reproducing the calculations {#appendix-f-reproduce .final-appendix visibility="uncounted"}

The pipeline and figure scripts use supplied local data and committed project/public summary tables. No monthly ground truth is fabricated. Full clean-copy reproduction is available through scripts/check_reproduction.py --data data. The final renderer needs installed Chrome and the existing Python Playwright tool; no presentation framework migration was introduced.

## 51. G1 · Annual steel output for the Méditerranée reporting unit {#appendix-g .final-appendix visibility="uncounted"}

Reporting-unit values are reported, not measured by this study, and unit boundaries may differ. The reference capacity is from 2025 and must not be presented as a verified 2023 BOF nameplate.

## 52. G2 · Reported furnace stops and restarts {#appendix-g-events .final-appendix visibility="uncounted"}

December 2022 BF2 idling, April 2023 restart and September 2023 BF1 idling are reported at month precision. The analyst's prior knowledge prevents a blind-validation claim.

## 53. G3 · Annual output and reporting boundaries {#appendix-g-plausibility .final-appendix visibility="uncounted"}

The implied H1 quantity is a subtraction conditional on matching reporting boundaries. Its envelope comes from industrial scenarios, not a measured monthly error model.

## 54. G4 · Methods tried and proposed follow-up tests {#appendix-g-alternatives .final-appendix visibility="uncounted"}

Additional thermal night observations, high-resolution imagery, SAR and atmospheric plumes are research options, not validated substitutes for site production labels. Steelmaking routes differ; sensor combinations require separate calibration.

## 55. G5 · Regional context {#appendix-g-region .final-appendix visibility="uncounted"}

Original map_region.jpg generated by make_maps.py region(). The new main site view uses supplied data and correctly positioned BF1/BF2 callouts; this wider map preserves regional context.

## 56. G6 · Mapped industrial assets {#appendix-g-site .final-appendix visibility="uncounted"}

Original make_maps.py site_views() image retained, including mapped sinter plant and control areas. Sinter plant naming comes from dated OSM source records, not an independent inference from spectral behaviour. Process attribution remains uncertain.

## 57. G7 · Furnace, plant and control polygons {#appendix-g-geometry .final-appendix visibility="uncounted"}

Generated by make_figures.py from the committed footprint/control geometries. Geometry validity is separate from validation of the activity signal or capacity mapping.

## 58. G8 · References {#appendix-g-references .final-appendix visibility="uncounted"}

Bibliography preserved from the original deck. Refer to metadata/sources.csv for exact dated source URLs and notes. Later references contextualize capacity but do not validate a 2023 monthly trajectory. Source numbers remain stable throughout the deck.
