# Historical review — superseded

The final 16-slide main investigation and 40-slide appendix are reviewed in [SCIENTIFIC_QA.md](SCIENTIFIC_QA.md). The complete original review is preserved in [archive/previous_review.md](archive/previous_review.md). The text below is a historical record and does not describe the final deck or establish independent review of the current version.

## Previous review of the 37-slide version

Four independent reviewers read `slides.qmd`, every rendered slide, the figures and their scripts, and checked
claims against the code, `outputs/`, `metadata/`, `docs/` and the public-data rerun.
Panel: remote-sensing scientist (RS), steel process engineer (PE), statistician (ST), scientific editor (ED).
Findings below are merged and de-duplicated. Items marked ✔ were re-verified against the files after the review.

**Verdict.** The numbers are right: every tonnage, percentage and count matches the outputs. The problems are in
what the slides *claim* those numbers show. Three storylines need correction before presenting:
the time-series figure hides a large post-split BF1 hot event, the "heat persists" lesson is a model artefact,
and the significance / replication language overclaims.

## Critical

| # | Slides | Problem | Evidence | Fix | By |
|---|---|---|---|---|---|
| C1 ✔ | 21, 22 | The time-series y-axis stops at 0.75 and silently drops 4 BF1 and 8 BF2 points. The largest BF1 value of the whole series is **after** the split: 14 Oct 2023, excess 1.044, 6 hot pixels. BF1 also reads 0.08–0.12 on 31 Oct, 5 and 8 Nov. The chips skip these dates; on 23 Jul and 20 Aug BF1 has no hot pixels in its buffer. Alt text "up to 0.7 … then nearly flat" is wrong. | `data/public_rerun_observations.csv`; `make_figures.py` `set_ylim(-0.08, 0.75)` | Show the full range (or symlog with clipped points marked), add 14 Oct to the chips, rewrite title, caption and alt text: "BF1 drops to near zero on most dates, with isolated hot events (e.g. 14 Oct)". | RS |
| C2 ✔ | 22, 27, 30, 31 + notes | The optical model's persistent "hot" probability at BF1 is a scaling artefact, not residual heat: after the split BF1 has hot pixels on only 2 of 29 dates, yet P(hot) ≥ 0.94. Noise-level excess ≈ 0.01 becomes z ≈ 2 via the 0.005 MAD floor, which fixed N(0,1)/N(3,1) emissions classify as hot. So "heat persists while throughput falls" and "a few hot pixels remain" are not findings. | `features.py:154`; `states.py`; rerun `inferred_states.csv` | Reframe M1 as a **mis-calibrated mapping** (the cold state is mis-specified for an idle industrial building), not as evidence that heat persists. Keep the central lesson but argue it from the mass-balance assumptions, not from the HMM. | RS, ST |
| C3 | 15 | The "Crude steel" heading in the dark final box can't be seen (navy on navy): the CSS targets `h3` but the heading is `span.h3`. | `styles.css` `.flow .box.final h3` | Add `.reveal .flow .box.final .h3 { color: var(--paper); }`. | ED |

## Major

| # | Slides | Problem | Evidence | Fix | By |
|---|---|---|---|---|---|
| M1 ✔ | 25 | "Statistically supported" overclaims. p = 0.056 is above 0.05. p depends strongly on block size (rerun: 0.002 / 0.016 / 0.038 / 0.274 for 1 / 2 / 4 / 8 views), and the 4-view block (~12 d) is shorter than the 14-day dwell the deck assumes. The test is unadjusted across facilities and features. | `temporal_checks.csv`; `temporal.py:90`; `docs/methods_and_assumptions.md:11` | Title: "A BF1 drop consistent with the documented idling; formal significance not established". Show the p range across block sizes. | ST, RS, ED |
| M2 ✔ | 22, 25 | The vegetated controls give **stronger** change statistics than BF1 in the rerun: control_east ΔBIC 28.3 (p 0.012), control_west 20.8 (p 0.002), sinter 21.2 (p 0.002), against BF1 10.4 (p 0.038). The slide 22 title "BF2 and the controls do not" is false. Their panel only looks flat because of its separate y-scale. | rerun `imagery_only_changes.json` | Retitle: "BF1 shows the largest drop; controls shift seasonally with much smaller amplitude". Plot the controls on the shared scale. Compare effect sizes, not p-values. | ST, RS, ED |
| M3 | 23 | "Independent check … gives the same answer" overclaims. It is a reprocessing check: same dates, code and analyst. The identical 1.16 Mt is automatic: the central scenario depends only on the split date and fixed loads. The table also omits differences: pre-split median 0.096 vs 0.055, 8-block p 0.274 vs 0.122, split range across variants 13 Aug–5 Sep, support range 5 Aug–9 Sep, and one hold-out fold at 14 Aug. The run also stopped before writing its final status. | `production.py:35-53`; rerun `sensitivity.csv`, `temporal_checks.csv`, `run_status.json` | Retitle "Reprocessing check on the public archive". Add rows for medians, 8-block p and the date range. State that the tonnage matches because the date matches. Don't bold 1.16 Mt. | ST, PE, RS |
| M4 | 22 vs 24 vs 25 | Three different before/after statistics for BF1 from two runs, never explained: 0.096 → 0.014 (rerun), monthly 0.054/0.041 → 0.011–0.017, and 0.055 → 0.013 (project). | slides | Label every figure and number with its run, or use one run per claim. | ED, ST |
| M5 | 25 | "Across 81 mask and feature variants … 27 Aug – 7 Sep": 81 = 27 masks × 3 features; the range holds for the adjusted feature only. The report adds that raw B12 gives 15 Sep – 25 Oct, which the slide drops. | `outputs/report.pdf` p. 2 | "Across 27 mask variants, the adjusted feature splits 27 Aug – 7 Sep; raw B12 gives 15 Sep – 25 Oct." | ST, RS |
| M6 | 11 | The physics is misstated. The B12/B11 radiance crossover is ≈ 1270 °C, not "about 1100 °C". The features use **reflectance**, so emission is divided by solar irradiance (B11 ≈ 246, B12 ≈ 85 W m⁻² µm⁻¹). B12 excess therefore exceeds B11 for molten iron and slag too (~1500 °C). The same emission also reads ≈ 2.4× higher in December than in July (sun angle), so the proxy is not seasonally stationary. The [Measured] tag on a physical premise is wrong. | Planck; ESA solar irradiance | Rewrite the title and caption. Explain radiance vs reflectance. Mention the seasonal sun-angle effect. Remove or replace the tag. | RS, PE, ED |
| M7 | 11 | The formula says "minus the same statistic in a local ring", but the code subtracts the ring **median** of B12 − B11. The ring also excludes industrial buildings + 60 m and water. | `features.py:147-149` | "top-3 mean of (B12 − B11) in the buffer **minus the median** of (B12 − B11) in the 80–180 m ring (industrial buildings and water excluded)". | RS |
| M8 | 15 | The production box describes M1 (capacity × state probability), but the primary M1_split uses no state probability: a fixed split date, with load before and after. "BF1 keeps a small residual load" presents an analyst stress value (3 %) as if it were a fact about the furnace. | `production.py`; `models.py`; A04 | "Capacity × assumed load before / after the imagery split (BF1 residual 3 %: analyst stress allowance)". Note M1 separately. | PE |
| M9 | 26 | "Estimated output roughly halves" reads as a finding, but the ~52 % ratio is fixed by assumptions A03–A05; the imagery only sets the date. | (1.5 + 0.06) / 3.0 = 0.52 | "Under assumed loads, central output drops to ~52 % after the imagery-detected split." | PE |
| M10 | 27 | "Would overstate output by about 40 %" treats M1_split as the truth. | `docs/methods_and_assumptions.md:19` | "Reading heat as operation gives 41 % more than the split scenario (1.63 vs 1.16 Mt); neither is validated." | PE, ST, ED |
| M11 | 26, 34 | The envelope 0.56–2.32 Mt is not one coherent scenario. 0.56 takes the lowest model for each month (M1 low in Jul–Aug, M1_split low in Sep–Dec); no single model reaches it. 2.32 needs a 4.6 Mt/yr ceiling at 100 % availability, above any reported year. Both ends clash with the annual report (slide 28). | `outputs/model_comparison.csv` | Say this explicitly, or quote the M1_split range 0.60–2.32 Mt with the caveat. | PE |
| M12 | 12 | "Masks never overlap, even with one-pixel halos", yet the map shows overlapping background rings. The map draws full rings without the industrial and water exclusions. "Native 20 m" holds for the rerun, not the project run (geographic resample). | figure; `docs/methods_and_assumptions.md:3` | "Extraction zones never overlap." Draw the real ring mask. State the grid per run. | ED, RS |
| M13 ✔ | 24 | The caption says monthly **mean**; the code computes a monthly **median**. "Four-fold" overstates: monthly ratios run 2.4–4.9 and the notes say 3–4. "BF2 keeps working" infers operation from heat. | `models.py:214-220` | "Monthly median"; "falls three- to four-fold"; "BF2 shows no sustained drop". | ST, RS, PE, ED |
| M14 | 28 | "Consistent with one furnace from September and BF2 back from April" mixes H1 and H2 history. The real point is that central loads give BF1 alone in Jan–Mar plus both furnaces in Apr–Jun ≈ 1.24 Mt (self-consistent), while M1 would leave only 0.77 Mt for H1. No epistemic tag on this slide. | recomputation | Rewrite with the H1 arithmetic; mention that M1 fits the annual figure worse; add [Assumed]. | PE, ED |
| M15 | 5 | Caption clipped at the bottom; the "3.8" label sits over the bar top. "≈ 60 % of nominal capacity" compares a 2023 reporting unit with a 2025 Fos reference; 2021 is an unverified GEM value. | screenshot; `production_history.csv` | Shorten the caption; "≈ 60 % of the later (2025) 4.0 Mt/yr reference"; flag 2021. | ED, PE |
| M16 | colour system | Blue / violet / orange are defined as Measured / Inferred / Assumed (slide 6), but charts also use blue for BF2, M1 (slide 27), the 1.24 Mt figure (slide 28) and the study-window box (slide 9). | screenshots | Keep blue/orange for BF2/BF1 in charts only; use neutral grey for models and derived values. | ED |

## Minor

| # | Slides | Problem | Fix | By |
|---|---|---|---|---|
| m1 | 15 | "4.0 Mt/yr ceiling at 90 % availability" is 3.6 Mt/yr effective and never binds in the central case. 4.0 Mt is a site figure, not a BOF rating. | "site 4.0 Mt/yr (2025 ref.) × 0.90 = 3.6 Mt/yr; not binding in the central case" | PE |
| m2 | 15 | 94 % metallic yield is optimistic (typical BOF 88–92 %; reviewer's industry knowledge, not in project files). BF ratings are unverified (A01) or of ambiguous basis (A02). | Add "unverified rating"; consider widening the yield range in the discussion. | PE |
| m3 | 9, 24 | "Both furnaces run at the start of July" and "BF2 keeps working" are inferences from heat. | "both show heat" or tag [Inferred]. | PE |
| m4 | 37 | "A clean-copy rerun matches eleven result tables within 10⁻¹²" does not cover the change-detection outputs, and `outputs/clean_reproduction.json` is not in the repo. | "40 synthetic unit tests; deterministic rerun reproduces 11 output tables (change-detection outputs excluded)". | ST |
| m5 | 18, 34 | "About every 3 days" is the median gap; p90 is 5 d (7 d in the rerun), and November has only 7 views. | Quote p90 and max too. | ST |
| m6 | 14 | "About 57 usable views" is the project run; the time series shown uses 50–51. | State the run. | ED |
| m7 | 8 | "Two blast furnaces 250 m apart" isn't shown on the figure; the BF labels are tiny; the caption says 20 m but the natural-colour bands are native 10 m (displayed at 20 m). | Add the distance; enlarge the labels; correct the caption. | ED |
| m8 | 7 | The "Étang de Berre" label is clipped at the map edge. | Move the label inward. | ED |
| m9 | 23, 28 | "H1 / H2" terminology vs "July–December" elsewhere. | Use month ranges everywhere. | ED |
| m10 | 2, 11, 32, 34 | Bad line breaks: "Fos-sur-/Mer", "1.6 / µm", "0.56– / 2.32 Mt". | Non-breaking hyphen and spaces. | ED |
| m11 | 11 | The formula box wraps mid-expression and uses an ASCII hyphen. | `white-space: nowrap`; a true minus sign. | ED |
| m12 | many | Title widows; empty lower thirds on slides 11, 25, 31, 32, 34; no gap under the KPI cards on slide 25. | Rebalance. | ED |
| m13 | 30, dark slides | Slide numbers are illegible on navy and orange; slide 30 has no eyebrow; dividers 06 and 07 have no subtitle question. | Lighter slide-number colour on dark slides; add the eyebrow and subtitles. | ED |
| m14 | 37 | The glow sits behind the reproduction command; references [1]–[8] are never cited on content slides. | Move the glow; add citation markers on slides 5, 9 and 17. | ED |
| m15 | data | The public-data cloud mask keeps SCL class 1 (saturated), and Sen2Cor may label strong hotspots as cloud (unverified). Same-day duplicates are chosen by tile cloud cover, not by cover over the site. | Note as a limitation of the reprocessing check. | RS |
| m16 | 1 | Presenter, affiliation, event and date placeholders are still in place. | Fill in. | ED |

## Checked and correct

Monthly scenarios (282 / 282 / 159 / 147 / 142 / 147 kt) and totals (1.16 / 1.63 / 1.51 Mt, +41 %); the 2.4 − 1.16 = 1.24 Mt split;
annual history 3.8 / 3.0 / 3.4 / 3.1 / 2.4 Mt; event months (BF2 Dec 2022 / Apr 2023, BF1 Sep 2023); coverage 57 / 73,
3.0 / 5.0 / 10 d, monthly counts 13 / 10 / 10 / 9 / 7 / 8; tile 31TFJ, 10:39–10:49 UTC overpass, 73 acquisitions (S2A 37, S2B 36);
hot-pixel rule; HMM settings; 499 permutations in blocks of 4; 40 test functions; furnace spacing ≈ 245–249 m;
SCL classes {3, 8, 9, 10} and DN / 10000 scaling for processing baselines 05.09–05.11; the roadmap matches the dividers; alt text present on every figure.

## Resolution (applied)

All critical and major findings, and every minor one except m15 (kept as a known limitation of the reprocessing check) and m16 (placeholders the presenter must fill), were addressed:

- **C1** Time series now shows the full range on a shared scale; filled/hollow markers show dates with/without hot pixels; 14 Oct is annotated and added to the chips. The chips slide now states the measured contrast: hot pixels in the BF1 zone on 11 of 22 dates before 5 Sep and on 2 of 29 after.
- **C2** The HMM panel and notes now describe the persistent P(hot) as a calibration failure, not residual heat. Slides 27, 30, 31, 32 and 36 were reworded to match.
- **C3** The heading in the final flow box is visible.
- **M1–M5** Change-detection slide retitled ("formal significance not established"); p range, multiple-testing caveat and feature-dependent dates added; controls' larger ΔBIC reported with effect sizes; replication slide renamed to a reprocessing check with medians, 8-block p, date ranges and the reason the tonnage matches; every number labelled with its run.
- **M6–M7** Physics slide corrected (radiance crossover ≈ 1270 °C; reflectance units explain why B12 dominates at tapping temperatures; seasonal sun-angle effect; formula now matches the code).
- **M8–M11** Production model described as capacity × assumed load around the imagery split; residual load flagged as a stress allowance; ceiling stated as 3.6 Mt/yr, not binding; the halving and the +41 % framed as consequences of assumptions; envelope ends explained.
- **M12** The zone map now shows the pipeline's actual masks (rings exclude both buildings + 60 m).
- **M13–M16** "Monthly median"; "three- to four-fold"; plausibility slide rewritten with the Jan–Jun arithmetic and tagged; capacity comparison caveated; models and derived values use neutral colours.
- Minor fixes: ceiling chip, unverified rating, "both show heat", reproducibility wording, p90 gaps, run labels, site caption, label positions, month-range terminology, non-breaking text, formula wrapping, divider subtitles, slide-number contrast, glow position, citation markers.

## Second pass (same panel)

The panel confirmed the first-round fixes; the numbers recompute. New or remaining items, all re-verified and applied:

- **14 Oct event** (RS): 56 % cloudy scene, both controls clouded, 3 possibly saturated pixels in the BF1 zone → caveated on the chips slide, time-series annotation and notes.
- **Buffer dependence** (RS ✔): in the rerun, 5 Sep appears only with the default 40 m buffer (20 m → 16 Aug, 60 m → 13 Aug) → reprocessing table, slides 25 and 31, title "same best split with the default mask".
- **HMM cause** (RS): attributed to the 0.005 noise floor in the score plus fixed emissions.
- **Hot-pixel contrast** (ST ✔): BF2 comparator added (14/22 → 16/28; sinter and controls 0/≈50); the cut-off is chosen from the same data, stated.
- **Wording** (ST, ED): "same acquisitions", not "same dates"; "absolute shift"; "significance not established" everywhere; monthly fold-change 2.5–5×, medians over 7–13 dates; run named on every number on slide 25.
- **Central lesson** (ED): now "Heat can roughly date a furnace change. The tonnes came from assumed loads; the imagery only set the date." M1 "did not work here" rather than "cannot". The hook is answered on slide 26 (≈ 0.5 Mt less than with both furnaces running, under the same loads).
- **Jan–Jun check** (PE): 1.10–1.24 Mt depending on BF2 ramp-up, consistent within rounding.
- **Layout and consistency** (ED): bottom clearance ≥ 70 px on every slide; citations [2], [4], [6], [7], [8] placed; eyebrow "Reprocessing check"; "month by month" on slides 13 and 15; ceiling chip restored; "scenario extremes" in the chart legend; tags on slides 19 and 23; HMM panel in violet; median labels moved; larger physics and zone figures; shorter titles with balanced wrapping; darker M0 colour; slide 5 notes corrected.

Still open: title-slide placeholders; whether the project-run "27 Aug – 7 Sep" range comes from exactly 27 adjusted fits (only the report text exists); `outputs/clean_reproduction.json` is not in the repository.

## Third pass: deck restructured around the brief (41 slides)

Panel: the four reviewers above plus a QAIrbon evaluator (EV) scoring against the technical-test brief.
Items marked ✔ were re-verified against the code or data.

**EV scores (/10):** Q1 estimate + QA 6 · Q2 frequency 7 · Q3 limits 6 · Q4 transfer 6 · techniques/sources explored 5 · communication 6 · consistency 7.
**Verdict:** strong, honest and reproducible; the weak point is that imagery supplies one date and every tonne comes from assumed loads; the deck is too long and too dense.

### Errors and overclaims to correct

| # | Slides | Problem | Fix | By |
|---|---|---|---|---|
| 1 ✔ | 30 | "Negative controls" reports only the hot-pixel test; the change test also flags both controls (ΔBIC 20.8, 28.3), so the false-alarm rate is not controlled. BF2 is an active reference, not a negative control. | Rename "Controls and reference"; report both facts. | ST, RS |
| 2 | 3, 30, 38 | Q1 "quality assured" — the checks support the **date**, not the tonnes. | "Date checked; tonnage rests on assumed loads, accuracy not measurable without labels." | PE, ST, ED |
| 3 ✔ | 3, 36, 38 | Q4 "site-agnostic / ran unchanged / transfers as is": the rerun was the same site; the code imposes UTM 31N (EPSG:32631) and hard-codes BF1/BF2. | "Likely for BF–BOF sites after parameterising projection and furnace list; untested on a second site." | RS, PE, ST, ED, EV |
| 4 | 3, 33 | "Regime change confirmed after 3–4 weeks": median ≈ 24 d, p90 ≈ 6 weeks, up to 7 in cloudy months; significance not established. | "Candidate flag after ~8 views: ~3.5 weeks median, up to ~7 in autumn; false-alarm rate unknown." | ST, RS |
| 5 | 30 | Backtest called "blind": dates are known; two events in one window; tests dating only. | Pre-register windows, features, mask; run the same scan on controls; report date error. | ST, PE |
| 6 | 29, 30 | "1.10–1.24 Mt consistent within rounding": 2.4 ± 0.05 implies 1.19–1.29 Mt; only the upper part fits. | "Partly consistent; requires BF2 near full load soon after restart." | PE, ST, ED |
| 7 | 35, 40 | Sensor remedies mismatched: Landsat SWIR and thermal are also blocked by cloud; TIRS is daytime, 100 m; Sentinel-1 does not see heat or plumes; S5P NO₂ cannot isolate the plant among refineries, port and Marseille. | Night heat: VIIRS Nightfire, ECOSTRESS; Sentinel-1 for stockpiles; NO₂ only regional or drop. | RS, PE |
| 8 ✔ | 27 | Split-date uncertainty not carried into tonnes: 13 Aug instead of 5 Sep changes Jul–Dec by ≈ 0.10 Mt (4.4 kt per day). | Show "± 0.1 Mt from split date" as a satellite-driven uncertainty. | EV |
| 9 | 30 card 2, 31 | Sensitivity quoted for project run only; rerun buffers give 13–16 Aug, raw B12 Sep–Nov; full range ≈ 8 Aug – 11 Nov. | Give both. | ST, RS |
| 10 | 35 | Missing limitation: one daily snapshot at 10:40 UTC of intermittent tapping → sampling noise (BF1 hot on only 11/22 dates while running). Customs data are national, not site-level; better: national monthly output (worldsteel / France Industrie Acier), ore/coal arrivals (AIS, port statistics). | Add row; correct remedies; split "significance" vs "date instability"; add "false-alarm rate". | RS, PE, ST |
| 11 | 36 | EAF/DRI descriptions imprecise: EAF taps molten steel but in batches inside enclosed shops; DRI is an enclosed shaft at ~900–1000 °C; "night-only" irrelevant. Revisit is 2–5 days depending on latitude and orbit overlap. | Rewrite per reviewers. | PE, RS |
| 12 | 3, 38 | Q1 not in customer form: annualised rate (≈ 2.3 Mt/yr, ≈ 58 % of reference), hot metal (≈ 1.05 Mt), confidence by step (timing high, tonnes low). | One answer box. | PE, EV |
| 13 | 30 card 6, 38 | "Reproducible" while change-detection outputs are excluded from the reproduction check. | State the scope. | EV |
| 14 | 16 vs docs | Ceiling "month by month" in the deck; docs say daily. (Code `engineering_months` applies it per month for the primary model.) | Note the difference in the notes. | EV |

### What would raise the score most (EV ranking, merged with panel)

1. Actually run the documented-event backtest (Dec 2022 BF2 idling, Apr 2023 restart) on the public archive, pre-registered, with controls.
2. Give the customer a defensible band (e.g. treat the 2.4 Mt annual total as a soft constraint, clearly labelled) and relegate the 0.56 / 2.32 extremes.
3. Trim to ~22–25 main slides; move statistical detail to an appendix; merge duplicates (3/38, 20/33, 30/34, 8/9, 14/16).
4. Use the steelshop and sinter zones, already masked, as extra activity signals.
5. Rank the limitations by impact and effort; give a concrete scaling plan (number of BF–BOF sites, mapping effort, calibration sites).
6. Show a mock weekly activity index for Q2.
7. Explore or at least discuss a second data source credibly (VIIRS Nightfire, AIS shipping).

### Likely panel questions (EV)

What does the satellite add over the capacity baseline? Isn't the 75 % load implicitly tuned to 2.4 Mt? Why believe the detection when controls score higher? Why keep the HMM? How would you scale to 50 sites and what accuracy would you promise?

### Third pass: resolution (applied)

All 14 corrections above were applied: controls card reports the flagged controls and the uncontrolled false-alarm rate; Q1 states "date checked, tonnes not"; Q1 adds the annualised rate (≈ 2.3 Mt/yr, 57 %) and hot metal (≈ 1.05 Mt); Q4 is "likely, untested" and names the two code changes (UTM 31N, BF1/BF2); detection delay is "~3.5 weeks median, up to ~7"; the backtest is "pre-registered", not blind; the Jan–Jun check is "partly consistent"; sensor remedies corrected (VIIRS Nightfire, ECOSTRESS; Sentinel-1 for stockpiles; Sentinel-5P dropped); split-date uncertainty ± 0.1 Mt shown; sensitivity ranges for both runs; the snapshot limitation and national/port data added; EAF/DRI wording and revisit range corrected; reproducibility scope stated; neutral colour for the four answer cards.
Steelshop and sinter signals were examined (sinter never hot; steelshop 4/21 → 11/26 hot-pixel dates) and are mentioned on the "Approaches tried" slide only, since they cannot be read as output.
Not applied (awaiting decision): trimming to ~25 slides, running the 2022–23 backtest, an annual-constrained customer band.

### Decisions taken after the third pass

- **Trimmed** to a 27-slide main talk (dividers removed) plus a 9-slide appendix.
- **Annual-constrained band** added as an optional, labelled customer range: 1.08–1.26 Mt (common load 73–88 %); the reference case reproduces 1.16 Mt.
- **Pre-registered backtest** run on 109 public Sentinel-2 dates (Oct 2022 – Jun 2023): BF2 idling dated 14 Dec 2022 and restart 5 Apr 2023, both inside the documented months; no false alarm on BF1 or sinter; vegetated controls flagged 3 of 4 times. See `backtest/`.

## Final pass (5 reviewers) and resolution

**EV verdict: pass, likely hire.** Scores: Q1 7.5 · Q2 7.5 · Q3 8 · Q4 7 · techniques 6.5 · communication 7.5 · consistency 7.5.
Applied after the final pass:
- Backtest wording: "both events detected in the right direction"; dates inside the month were likely by design; W2 at the 8-view edge; BIC pass rule (p < 0.05 would fail the restart); same-day control shift; winter coverage; steelshop noted as exploratory (backtest/RESULTS.md).
- Annual band recomputed with BF1 split within September, BF1/BF2 capacity ratio 0.8–1.2 and BF1 residual 0–3 %: **1.07–1.37 Mt**, load 70–84 %; labelled "fitted, not validated" everywhere; "never used to fit" claims restricted to the central case.
- Split-date effect stated as −0.10 / +0.01 Mt (adjusted feature), up to +0.3 Mt with raw-B12 dates; ranges figure updated.
- Winter coverage added to Q2 and Q3; roadmap marks data details as appendix; appendix slides uncounted (counter reads /27).
Rejected after checking: "57 % should be 58 %" (1.158 Mt over 184 d = 2.30 Mt/yr = 57 %); "title placeholders" (already filled).
Not done (would need new data or work): national monthly output check, mock weekly index, calibrated detector null.
