# Scientific defense rehearsal

The presentation supports a reproducible production scenario conditioned on assumed industrial inputs. The imagery suggests a change near BF1; monthly production accuracy and prospective shutdown detection remain unmeasured.

Use the short answers aloud, then open the supporting detail if challenged. The six questions below follow the latest review. The methodology overview is main slide 6; the detailed steps follow it.

## 1. Why B12−B11 instead of TOA radiance?

**Answer, about 40 seconds:** “I used the supplied L2A reflectance to build an exploratory local contrast: the three strongest B12−B11 pixels near each furnace, relative to a background ring. I have not shown that this performs better than TOA radiance. This contrast can contain reflected sunlight, hot-material emission and processing effects. I would compare matched L1C and L2A acquisitions before choosing a physical model. The current result identifies a local radiometric change; it does not measure temperature or operating load.”

**If asked about product levels:** L1C contains TOA reflectance; L2A contains atmospherically corrected surface reflectance. L1B contains TOA radiance. L1C metadata provide the quantities needed to convert TOA reflectance to radiance. Decode digital counts using the product's scale and offsets first. Do not treat L1C as radiance or attempt to recover TOA radiance by merely rescaling L2A. [Copernicus product definitions and conversion](https://sentiwiki.copernicus.eu/web/s2-products).

**If asked whether radiance solves the problem:** A radiance comparison would test an alternative observable. Solar reflection, atmospheric effects, mixed pixels and uncertain source geometry would still need modeling. Neither two bands nor a different unit automatically identifies temperature or throughput. Compare the alternatives on identical dates, masks and independent event labels; check metadata, sun geometry, saturation and spatial alignment.

**If asked whether the hotspot belongs to the furnace:** “I cannot establish that from the footprint alone. The BF1 hotspot is near the extraction edge and may include hot-material handling. I describe it as a SWIR signal in the furnace's neighbourhood. I would inspect the source location across dates, use higher-resolution industrial layouts and compare nearby industrial surfaces with similar materials and viewing conditions.” OSM identifies mapped assets; it does not establish which process produced a pixel's signal.

References: main slides 3–7; appendix B2–B3; [feature extraction](../../qairbon_steel/features.py), [reflectance preparation](../../qairbon_steel/preprocess.py).

## 2. Why are the controls more significant, and how would you handle seasonality?

**Answer, about 45 seconds:** “The test operates on ranks, so significance does not measure thermal amplitude. A small, orderly seasonal shift can separate ranks more clearly than a larger but intermittent furnace signal. The controls therefore expose a specificity problem. I would calibrate the full detector on independently labeled non-event periods, use matched industrial controls and test amplitude and persistence criteria on held-out data. The current p-values do not establish a reliable industrial event detector.”

The public BF1 proxy changes by about 0.083, versus less than 0.010 in each control. Yet their best-split results are:

| Public run | ΔBIC | Four-view block p | Best split |
|---|---:|---:|---|
| BF1 | 10.4 | .038 | 5 September |
| Control W | 20.8 | .002 | 4 November |
| Control E | 28.3 | .012 | 12 November |

These are each area's own best split, not a comparison at one common event date. They do not provide a causal difference-in-differences estimate. Keep them separate from the supplied-data BF1 p-values, .056 and .122 for four- and eight-view blocks.

**What the permutation test does cover:** The code scans all admissible split dates again within each of 499 block permutations, requiring eight usable observations on each side. It compares the maximum split statistic under an approximate block-exchangeable null. Thus the date search is repeated in the null procedure. It does not account for all analyst choices across masks/features or establish that a seasonal time series satisfies that null. Four views also span different calendar durations when observations are missing.

The slide-8 chart divides the 57 supplied-run average ranks by 57. It preserves order and ties, not original SWIR amplitude; the earlier raw-value chart uses the separate public run.

The implementation reports G = n log(SSE₀/SSE₁) and ΔBIC = G − 2 log(n), on ranked observations. Read ΔBIC as the implemented model-comparison score, not an effect size or calibrated industrial specificity.

**Next experiment:** Select industrial controls and no-event periods independently of the observed split. Learn seasonal adjustments and choose amplitude/persistence rules using training periods only. Freeze the entire procedure, including mask/feature selection, before testing held-out sites and periods. Report false alerts per site-month, event recall and precision, with uncertainty and missing-data coverage. A few selected controls cannot calibrate a false-alarm rate.

References: main slide 8; appendix C7, F1; [change-point implementation](../../qairbon_steel/temporal.py), [scientific QA](SCIENTIFIC_QA.md).

## 3. How did you calibrate BF2's 75% load?

**Answer, about 35 seconds:** “I did not calibrate it. It is an analyst scenario input, held constant because I have no validated mapping from SWIR intensity to utilization. Varying it from 55% to 90%, with other inputs fixed, gives 0.935 to 1.316 Mt. That 381 kt span is about 33% of the central result. Production or process records are needed to estimate actual load and measure monthly error.”

The 55–90% bounds are documented assumptions, not observed BF2 limits. The 75% value is neither a fitted estimate nor the midpoint of those bounds. BF1's 75% pre-change load and 3% residual load are also assumptions. An apparent fluctuation in BF2 SWIR does not justify translating it into a proportional load fluctuation.

The 381 kt is the **full endpoint-to-endpoint span**, not ±33%, a confidence interval or an estimated prediction error. Its position in the tornado chart depends on the chosen bounds and on holding other inputs central. Interactions and alternative structural mappings require separate experiments.

The daily calculation converts assumed hot metal into steel equivalents using scrap as a fraction of total metallic charge and metallic yield, combines furnaces, then applies the site ceiling. Capacity units and the exact 2023 capacity basis still require verification. Internally consistent accounting cannot establish that the inputs describe actual production.

References: main slides 9–12; [assumptions](../../metadata/assumptions.yaml), [sensitivity endpoints](data/final/one_at_a_time_sensitivity.csv), [accounting implementation](../../qairbon_steel/scenario_analysis.py).

## 4. Why does the HMM remain active when hot pixels disappear?

**Answer, about 40 seconds:** “The HMM receives a continuous background-normalized score, not the hot-pixel flag. A scene can have no pixels above the fixed hot thresholds while retaining a positive normalized contrast. The assumed emission distributions can then favor the high state, and temporal smoothing can reinforce it. Those probabilities have not been calibrated against furnace operating labels. Their disagreement with the hot-pixel record is a reason to reject their direct use as operating probabilities.”

The hot flag requires B12 > .30 and B12−B11 > .10. The continuous score divides local excess by the larger of 1.4826 times background MAD and .005. For illustration, excess .010 with denominator .005 gives z = 2 even without a threshold-crossing hot pixel. This is an arithmetic example, not a claim about every post-change observation.

The HMM assumes score distributions N(0,1) and N(3,1), equal initial priors, and a central 14-day mean dwell time. With equal priors and one observation, its high-state probability is sigmoid(3z − 4.5): z = 2 gives approximately .818. Assumed emissions and a small normalization denominator can therefore matter before smoothing. Persistence alone is not the full explanation.

Forward/backward smoothing also uses future observations. It is retrospective. The primary split-based production scenario bypasses this HMM-to-operation mapping. The roughly 1.63 Mt optical-state alternative demonstrates mapping sensitivity; neither output is validated against actual tonnage.

**Next experiment:** Obtain independently labeled operating and idle periods, including hot-material handling. Compare the continuous indicator, a simple threshold baseline and a calibrated state model. Evaluate probability calibration and event discrimination on held-out data. Use causal filtering, rather than retrospective smoothing, for any proposed online alert.

References: appendix C5, E2–E3; [HMM and emissions](../../qairbon_steel/states.py), [feature definitions](../../qairbon_steel/features.py).

## 5. Can the system reliably detect a shutdown within one week?

**Answer, about 30 seconds:** “That performance has not been tested. I can refresh an indicator when usable imagery arrives. In this supplied collection, gaps between jointly usable views reach about ten days. The offline change test also needs eight observations after a candidate split, and the HMM uses future observations. A weekly display is feasible as a reporting schedule; reliable one-week shutdown detection requires a separate causal evaluation.”

Eight usable future views take a median approximately 24.4 days for the collection's eligible starts. This is a data-collection statistic, not a measured alert delay. Missing acquisitions, clouds and minimum observation requirements all affect latency.

The 5 September candidate is the midpoint between observations on 4 and 6 September. That bracket concerns the sampled signal change. Public reports identify the shutdown month, so they do not validate a one-day industrial event date. The broader exploratory profile support is not a confidence interval.

**Next experiment:** Replay acquisitions chronologically with only information available at each date. Set the decision rule before testing. Measure delay from independently dated events, false alerts per site-time and missed events; retain uncertainty when event labels give only intervals. Show the last usable observation date and QA status in a monitoring product.

References: main slide 13; [acquisition QA](data/final/acquisition_qa_timeline.csv), [temporal checks](data/final/project_temporal_checks.csv).

## 6. What is validated, and what would you test on a second plant?

**Answer, about 40 seconds:** “The repository checks numerical accounting and reproduces the supplied-data pipeline. The satellite observations show a local signal change. We have not measured monthly production error, established its physical attribution or calibrated prospective event detection. On a second BF–BOF plant, I would freeze the method before testing and obtain independent production records, dated process events and no-event periods. I would evaluate both tonnage error and event detection against simple baselines.”

### Required records and a fallback

Monthly site production and process records have not been obtained. Request operator-provided monthly crude-steel/hot-metal totals, scrap and process records, and dated event logs with labeled non-event periods. Independently documented site-level monthly reports could also serve if dates, units and reporting boundaries match. These are proposed sources to obtain, not datasets already available to this project.

Without monthly production, evaluate only the documented event and non-event task, with date-label uncertainty and observation coverage. Retain conditional tonnage scenarios but do not report monthly prediction error. Keep the reserved site's outcomes out of threshold, feature and load calibration. If enough plants are available, repeat the experiment with one whole plant held out in each fold; fit and select settings using only that fold's training plants.

### What was recalculated?

| Result / check | Work completed | What it supports |
|---|---|---|
| Supplied-image pipeline | Reran 949 rasters across 73 acquisitions; froze observations, scene QA, change and sensitivity results, and scenarios | Reproduction of the supplied-data analysis |
| Daily/monthly accounting and tornado | Recomputed furnace contributions and all 20 OAT endpoints; checked against the engineering model | Consistent arithmetic under stated assumptions |
| Software checks | 45 passing tests; clean source-copy run matches 11 tables within 1e−12 tolerances | Software behavior and reproduction in the same dependency environment |
| Public-run observations | Recounted/recalculated descriptive values from committed observations and summary; no fresh raw-pixel reprocessing | Traceable summaries of the retained public run |
| Public eight-view p = .274, buffer/full-feature sensitivity | Retained earlier reported results; complete experiment tables absent | Historical sensitivity results with incomplete reproduction |
| Historical BF2 backtest | Retained earlier results; detailed W1/W2 tables and full historical scenes absent | Retrospective reported results, not independently rerun validation |
| Annual-constrained exercise | Reran the separate fit | Conditional annual-constrained scenario; no independent monthly validation |
| Charts and PDF | Checked deterministic new plots, original figure hashes and rendered layout | Artifact integrity and readability |

The 11-table clean comparison does not include a numerical JSON change-point comparison. A clean source copy uses the same environment and implementation; it is not an independent implementation. Neither 45 tests nor matching model totals measures industrial prediction accuracy.

### Second-plant experiment

1. Choose another BF–BOF site with a different layout. Establish dated asset footprints, process routes, capacity units and production boundaries. Obtain event logs, no-event labels and monthly site production; furnace/process measurements would help calibrate load.
2. Collect comparable acquisitions over multiple seasons. Audit scale/offset metadata, QA and alignment. Include matched industrial controls and compare L1C-based radiance with the existing L2A contrast on the same sample.
3. Separate training sites/periods from the held-out plant. Fit any seasonal corrections, emission models, thresholds and industrial calibration using training data only. Freeze the pipeline before evaluating the held-out plant; do not select features using its event date.
4. Compare quantity MAE and bias with transparent production baselines using identical periods and unit boundaries. Compare event precision/recall, false alerts per site-month and causal detection delay, with coverage and uncertainty. Report interval-censored event labels honestly. Agree operational acceptance criteria before inspecting test outcomes.

References: [scientific QA](SCIENTIFIC_QA.md), [clean reproduction](review/clean_reproduction.json), [historical backtest scope](backtest/RESULTS.md).

## Ten-minute mock interview

Spend one minute answering each of the six questions without reading. Use the next three minutes for follow-ups: “Does the hotspot belong to the furnace?”, “Did the permutation repeat the split search?”, and “Is 381 kt your error bar?” Finish by explaining the reproduction table in one minute. If a requested measurement is absent, say so and name the experiment that would supply it.

Use the [French memory sheet](DEFENSE_CHEAT_SHEET.md) before rehearsal and the [English oral script](ORAL_SCRIPT.md) for the main talk. The existing [27 questions](questions_jury.md) cover the broader discussion.
