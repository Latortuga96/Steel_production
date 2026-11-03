# Figure inventory

Original figures are byte-for-byte unchanged and each remains in the live presentation. Page numbers include the appendix. Source blocks/functions identify exact generators; retained prior outputs are not rebranded as new validation.

| Figure | Generator | PDF page(s) | Inputs and status |
|---|---|---|---|
| `figures/chips_bf.jpg` | `scripts/make_maps.py:233 (chips)` | 4 | Public L2A crops / dated OSM geometry; locator also uses Natural Earth. retained original image; public pixels not reprocessed. |
| `figures/cover_swir.png` | `scripts/make_cover_image.py:17 (main)` | 1 | Supplied 20230708T102601 B12/B11/B8A; fixed stretch; UTM31N 20 m. retained original supplied-image background. |
| `figures/fig_acquisitions.svg` | `scripts/make_figures.py:350–371 (top-level figure block)` | 20 | data/acquisitions.csv; 73 public acquisition/cloud records. retained original figure; see source inputs and scientific QA. |
| `figures/fig_activity.svg` | `scripts/make_figures.py:2–112 (top-level figure block)` | 42 | outputs/monthly_production_estimates.csv; project monthly observed proxy. retained original figure; see source inputs and scientific QA. |
| `figures/fig_activity_main.svg` | `scripts/make_main_activity.py:17 (main)` | 27 | data/public_rerun_observations.csv and public_rerun_summary.json. retained original public-rerun scatter. |
| `figures/fig_annual.svg` | `scripts/make_figures.py:240–261 (top-level figure block)` | 51 | Reported 2019–2023 unit totals and 2025 reference capacity [1,5]. retained original figure; see source inputs and scientific QA. |
| `figures/fig_backtest.svg` | `scripts/backtest_summary.py:64 (main)` | 31 | Historical W1/W2 run observations and change summaries (not available locally). reported result; not independently reproduced. |
| `figures/fig_bands.svg` | `scripts/make_figures.py:464–489 (top-level figure block)` | 39 | Retained hardcoded prior range endpoints; annual fit regenerated separately. retained original figure; see source inputs and scientific QA. |
| `figures/fig_coverage.svg` | `scripts/make_figures.py:170–184 (top-level figure block)` | 21 | outputs/coverage.csv; project usable-date aggregation. retained original figure; see source inputs and scientific QA. |
| `figures/fig_models.svg` | `scripts/make_figures.py:142–169 (top-level figure block)` | 41 | outputs/model_comparison.csv; M0/M1/M1_split scenario totals. retained original figure; see source inputs and scientific QA. |
| `figures/fig_models_monthly.svg` | `scripts/make_figures.py:327–349 (top-level figure block)` | 40 | outputs/model_comparison.csv; monthly M0/M1/M1_split scenarios. retained original figure; see source inputs and scientific QA. |
| `figures/fig_monthly.svg` | `scripts/make_figures.py:113–141 (top-level figure block)` | 36 | outputs/monthly_production_estimates.csv; central/low/high scenarios. retained original figure; see source inputs and scientific QA. |
| `figures/fig_planck.svg` | `scripts/make_figures.py:293–326 (top-level figure block)` | 23 | Illustrative Planck-law curves, constants and band intervals. retained original figure; see source inputs and scientific QA. |
| `figures/fig_plausibility.svg` | `scripts/make_figures.py:440–463 (top-level figure block)` | 53 | Project scenarios and reported annual 2.4 Mt; boundary-conditional subtraction. retained original figure; see source inputs and scientific QA. |
| `figures/fig_site.svg` | `scripts/make_figures.py:185–239 (top-level figure block)` | 57 | metadata/facilities.geojson; projected facility/control geometry. retained original figure; see source inputs and scientific QA. |
| `figures/fig_timeline.svg` | `scripts/make_figures.py:262–292 (top-level figure block)` | 52 | Reported industrial event months [3,4]. retained original figure; see source inputs and scientific QA. |
| `figures/fig_timeseries.svg` | `scripts/make_figures.py:372–439 (top-level figure block)` | 26 | Committed public-rerun observations, summary and states. retained original figure; see source inputs and scientific QA. |
| `figures/map_locator.png` | `scripts/make_maps.py:78 (locator)` | 3 | Public L2A crops / dated OSM geometry; locator also uses Natural Earth. retained original image; public pixels not reprocessed. |
| `figures/map_region.jpg` | `scripts/make_maps.py:113 (region)` | 55 | Public L2A crops / dated OSM geometry; locator also uses Natural Earth. retained original image; public pixels not reprocessed. |
| `figures/map_site.jpg` | `scripts/make_maps.py:204 (site_views)` | 56 | Public L2A crops / dated OSM geometry; locator also uses Natural Earth. retained original image; public pixels not reprocessed. |
| `figures/map_zones.jpg` | `scripts/make_maps.py:266 (zones)` | 24 | Public L2A crops / dated OSM geometry; locator also uses Natural Earth. retained original image; public pixels not reprocessed. |
| `figures/final/sensitivity_top_five.svg` | `scripts/build_final_figures.py:407 (tornado_main)` | 11 | Five largest rows from the unchanged one-at-a-time table; same Mt endpoints and central output. new deterministic calculation / plot. |
| `figures/final/bf1_change_scan.svg` | `scripts/build_final_figures.py:219 (change_explanation)` | 8 | Frozen supplied-image BF1 contrasts, average ranks / n, existing candidate date and fitted mean ranks. new deterministic calculation / plot. |
| `figures/final/activity_timeseries.svg` | `scripts/build_final_figures.py:103 (time_series)` | 5 | Committed public-rerun usable observations; medians recomputed at selected BF1 split. new deterministic calculation / plot. |
| `figures/final/hot_pixel_contrast.svg` | `scripts/build_final_figures.py:251 (hot_pixel_comparison)` | 32 | Committed public-rerun observations; hot-pixel presence recounted with explicit denominators. new deterministic calculation / plot. |
| `figures/final/monthly_furnace_contributions.svg` | `scripts/build_final_figures.py:299 (production)` | 10 | Supplied-run candidate date + metadata/assumptions.yaml + authoritative daily engineering balance. new deterministic calculation / plot. |
| `figures/final/sensitivity_tornado.svg` | `scripts/build_final_figures.py:344 (tornado)` | 45 | Assumption low/base/high bounds + project BF1 exploratory split profile; one input varied at a time. new deterministic calculation / plot. |
| `figures/final/acquisition_qa_timeline.svg` | `scripts/build_final_figures.py:435 (qa_timeline)` | 13, 22 | Frozen supplied-run observations and scene_qa.csv; no public QA pooling. new deterministic calculation / plot. |
| `figures/final/site_truecolour_swir.svg` | `scripts/build_final_figures.py:603 (scene_images)` | 3 | Supplied 8 July bands; dated OSM footprints; projected metric display. new deterministic calculation / plot. |
| `figures/final/spatial_extraction.svg` | `scripts/build_final_figures.py:603 (scene_images)` | 7 | Actual supplied reference-grid masks and pixel QA; 8 July scene. new deterministic calculation / plot. |

The new editable industrial mass balance is native HTML in `scripts/assemble_final_deck.py` / `slides.qmd`, main page 9, with its quantities calculated from the assumption file. Its preview is `review/plots/industrial_mass_balance.png`.
The native control-comparison table on appendix page 32 is generated by `scripts/assemble_final_deck.py` / `controls_table()` from `data/public_rerun_summary.json`. The transfer workflow on page 15 is editable HTML/CSS in the same assembler and `styles.css`.
The annual reporting comparison on page 12 is editable HTML/CSS generated by `scripts/assemble_final_deck.py` / `annual_reporting_chart()`. `scripts/annual_extension.py` calculates an assumed H1 daily model without the reported annual total as a numeric input, adds unchanged frozen H2, and saves 365 daily/12 monthly rows. The two full-year bars share one zero-based Mt scale. H1 remains a post-hoc engineering assumption, not a satellite estimate or blind validation. Report sources: `data/annual_reporting_context.json`.

Old sources remain in `archive/pre_final_39slides.qmd`; baseline hashes in `archive/figure_hashes.json`. Machine-readable inventory and checks: `review/scientific_audit.json`.
