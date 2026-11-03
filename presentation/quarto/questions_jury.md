# Interview questions and suggested answers

Main slides 1–17. Appendix anchors identify supporting evidence; page numbers are listed in FIGURE_INVENTORY.md. All answers distinguish observed radiometry from assumed industrial output.

For the six scientific objections in the latest review, use the [detailed defense guide](DEFENSE_GUIDE.md) and [French memory sheet](DEFENSE_CHEAT_SHEET.md). They include radiance/product-level distinctions, the HMM mechanism and exact reproduction scope.

1. **How close is 1.16 Mt to reality?** We cannot measure the error without monthly site production records. The 1.16 Mt result depends on the stated assumptions. Annual compatibility is a weak plausibility check. Main 10, 12; G3.

2. **What does the satellite add if loads determine tonnes?** It suggests a transition date and distinguishes activity behaviour across furnaces. It does not supply utilization, scrap or yield. Main 5, 9–11.

3. **Why 75% load and 3% residual?** Both are analyst scenario choices. The supplied data do not establish BF2's actual load. The documented 55–90% range tests sensitivity around 75%; it is not an observed range or evidence that the central value was correct. The 3% allowance lets the low-activity scenario retain some output without claiming measured shutdown production. Operator records are needed to justify these loads for Fos-sur-Mer. Main 9, 11; D5–D6.

4. **Did you fit the primary result to the annual 2.4 Mt?** No. Annual-constrained fitting is a separate experiment producing 1.07–1.37 Mt under additional assumptions. Neither fit nor compatibility validates monthly output. Main 12; E1, G3.

5. **Why not divide annual production by two?** That assumes equal production across semesters despite furnace events. The difference between 1.16 and 1.20 Mt is not a prediction error. Main 2, 12; G2–G3.

6. **Why SWIR contrast rather than TOA radiance?** The supplied L2A data support an exploratory local contrast, with no demonstrated advantage over radiance. Reflected sunlight, possible thermal emission and processing effects contribute. L1C contains TOA reflectance and metadata for radiance conversion; L2A is surface reflectance. Compare matched products against independent labels before choosing a physical model. Main 7; B1; defense guide question 1.

7. **What is the exact indicator?** Mean of the three largest target B12−B11 values minus the background-ring median. Target extends 40 m beyond the footprint; background is an 80–180 m ring with exclusions. Main 7; B2–B3.

8. **How are clouds handled?** Align bands/masks, apply cloud and bright-cloud screening, validate finite/range/footprint coverage and require at least 80% clear target pixels. Scene cloud percentage alone does not determine acceptance. Main 7, 13; A2–A3.

9. **Where do the footprints and sinter label come from?** Dated OSM geometries and tags, not satellite inference of process identity. Control areas are analyst-defined reference polygons. Neither source proves activity or capacity. Main 3; G6–G7; metadata provenance.

10. **Is the 5 September change statistically significant?** Not established. Project p = 0.056 with four-view blocks and 0.122 with eight; mask/feature selection and changing controls remain unresolved. Main 8; C3, C7.

11. **Why use ranks and BIC?** Ranks reduce the influence of extreme values; BIC compares a one-change representation to no change with a complexity penalty. A BIC gain is not calibrated event-detection specificity. Main 8; C4.

12. **Why block permutations?** To preserve some local serial structure instead of shuffling every view independently. Dependence assumptions and block length matter. Public p = 0.038 becomes retained p = 0.274 with eight-view blocks. Main 8; F1.

13. **Is 5 September independently confirmed?** Reports identify September, not the day, and the analyst knew the history. A default-mask reprocessing match is reproducibility, not blind validation. Main 2, 8; F1, G2.

14. **What about the October BF1 event?** The 14 October observation remains in the chart. It could reflect hot-material handling, contamination or other activity; the scene is cloudy and has possible saturation. BF1 cannot be described as optically dark throughout the period after the split. Main 4–5; C1.

15. **Why does the HMM stay high without hot pixels?** It uses a continuous normalized contrast, not the binary hot-pixel count. Fixed emissions can favor the high state even at moderate positive scores; persistence and future observations in retrospective smoothing also affect it. Its probabilities are uncalibrated against operation. Using them as operation yields roughly 1.63 Mt, showing mapping sensitivity. E2–E3; C5; defense guide question 4.

16. **Why are the controls more significant?** Rank-based scores measure separation, not physical amplitude. Small regular shifts can score above larger intermittent changes. Each area's test selects its own best date; control splits are in November. Specificity remains unresolved. Calibrate the full procedure on non-event periods and matched industrial controls, then test it prospectively. Main 8, 14; C1, C7; defense guide question 2.

17. **How is hot metal converted into crude steel?** Divide hot metal by one minus scrap's fraction of total metallic charge, then multiply by metallic yield. Combine furnace contributions before the daily site cap. Main 9; D2, D6.

18. **Can each furnace really produce crude steel?** Furnaces produce hot metal. The stacked chart allocates downstream steel equivalents by hot-metal source under common scrap/yield. They allocate the modeled site total; separate steel streams were not measured. Main 10; D6.

19. **Where does the ceiling apply?** After combining both furnaces, every day, before monthly aggregation. Central inputs never bind; low-availability cases can bind and are checked against the existing engineering model. Main 9; D6; scenario tests.

20. **What drives uncertainty?** BF2 assumed load is largest in the documented one-at-a-time comparison, followed by other industrial assumptions. A no-reduction structural stress is a different question and can exceed those individual spans. Main 11; E5–E6.

21. **Are the displayed ranges confidence intervals?** No. Combined extremes, all-feature timing sensitivity, profile-date sensitivity and annual-fit ranges use different assumptions. None has a calibrated probability interpretation. Main 11; E1, E5–E6.

22. **Can you issue weekly shutdown alerts?** We could update the activity indicator weekly, but we have not tested reliable shutdown alerts. Eight usable future views take a median about 24.4 days in this collection; we have not measured how quickly an alert would follow a real event. Main 13; A4.

23. **Why 57 versus 50 usable dates?** Supplied and public data use different grids and cloud masks. Keep each run's medians, counts and statistics separate. Same central tonnes follow from the same default split, not independent industrial confirmation. Main 5, 8, 13; F1.

24. **How strong is the historical BF2 backtest?** Reported December decline has stronger support (ΔBIC 21, p .014) than April restart (ΔBIC 5.6, p .19). Known months and constrained windows are retrospective; detailed result tables are missing here. C6.

25. **Which additional sensors would you test?** Night-time thermal (VIIRS/ECOSTRESS), higher-resolution observations and Landsat SWIR could add different evidence; SAR could track stockpile changes; plume observations would add a different signal. Sampling, weather, scale and process attribution still require calibration. Main 14; G4.

26. **What would make this transferable?** Reliable route/asset definitions, per-site projection and capacity configuration, consistent QA, matched controls and industrial labels. Hold out entire sites. EAF and DRI need distinct observables and mappings. Main 15.

27. **What would you do first with more time?** Obtain site production/process records and non-event labels, then test whether indicators improve held-out quantity estimates and prospective alerts. Reproducing the pipeline checks its calculations. Production records are still needed to measure accuracy. Main 14–16; F5.
