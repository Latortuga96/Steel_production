# Fos-sur-Mer steel production feasibility

Reproducible Sentinel-2 analysis for **July-December 2023**. Final English report: **outputs/report.pdf**, maximum two pages. Source, tests, machine-readable results and figures: **outputs/submission.zip**. Original imagery remains immutable and is supplied separately.

The images show a lower BF1 optical proxy around early September. A second optical-state method still detects persistent anomalies near both furnaces. Neither quantity measures furnace throughput. The project therefore compares conditional production scenarios instead of presenting an unidentifiable monthly regression as a validated prediction.

## Install and run

Python 3.11+. Recorded dependency versions are in outputs/environment.json. After installation, the analysis runs offline from included source metadata and the supplied rasters.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -e ".[dev]"
.\.venv\Scripts\python -m qairbon_steel.cli all --config config.example.yaml
```

From an extracted archive, provide the original data separately:

```powershell
python -m qairbon_steel.cli all --config config.example.yaml --data "C:\path\to\original\data"
```

Input layout: data/YYYYMMDDTHHMMSS/{B01,B02,B03,B04,B05,B06,B07,B08,B8A,B09,B11,B12,CM}.tif. Config paths resolve relative to the YAML file; --data and --output override them. Raw files need not be moved or duplicated. Missing inputs produce a precise failure and no invented observations.

Individual commands: validate-data, run, report, package. The all command executes audit, features, spatial/spectral/temporal tests, state inference, scenarios, figures, pytest, report, consistency checks and archive creation. Standalone software checks: python -m pytest -q. Optional network research scripts are separate from offline analysis.

## Read the answer correctly

- **Measured:** reflectance distributions, target/background anomalies, hot-pixel fractions, coverage and usable observation gaps in 73 acquisitions / 949 rasters.
- **Inferred:** date-independent changes and assumed-model optical-state probabilities. A high optical probability is not calibrated furnace-operation truth.
- **Assumed:** conditional loads, optical-to-operating-state mapping, historical unit capacities, scrap/yield and steelshop availability.
- **Not identified:** absolute monthly steel production accuracy, exact outage day, night-only activity, calibrated probability intervals and online detection latency.

The authoritative six-month table is **outputs/monthly_production_estimates.csv**, with units, optical probabilities, observed activity, valid dates, gaps, utilization scenarios, tonnes and flags. Operation probabilities remain null because they are not calibrated by available labels. CSV and Parquet scene features are identical. **outputs/model_comparison.csv** compares M0 (capacity-only), M1 (diagnostic optical-to-operation mapping, rejected as primary) and M1_split (primary lower-load interpretation of the BF1 change). M2 historical calibration is explicitly not fitted. **outputs/monthly_production.csv** gives the primary split-to-load calculation with its engineering-only envelope; the authoritative table adds structural model uncertainty.

The central regime-conditioned H2 scenario is approximately **1.16 Mt**. M0 assumes 75% site utilization and gives **1.51 Mt**. The optical-to-operation diagnostic gives **1.63 Mt**, but is rejected as primary because persistent heat conflicts with documented BF1 idling. This difference is structural uncertainty, not measured performance. The combined low/high envelope is approximately **0.56-2.32 Mt**, conditional on stated assumptions and not a confidence interval or identified physical bound. In the upper stress, 4.6 Mt/year is a different capacity from the provisional 4.0 Mt reference; utilization above 100% of that reference is not overload of its own scenario capacity.

The company reports 2.4 Mt in calendar 2023 for Mediterranee (Fos plus Saint-Chely finishing). Attribution of crude steel to Fos is plausible, but annual entity output is not a monthly/H2 target. It is never fitted or used to trim scenarios. No tonnage MAE/MAPE or per-scene classification accuracy is claimed. Source and capacity limitations are explicit.

## Methods and evidence

The retained SWIR grid respects the information content of native 20 m B11/B12. Floating inputs are already reflectance; integer DN scaling needs explicit metadata. CM=0 is clear despite its nodata tag. Cloud margins, footprint edges, bright-cloud leakage, outliers and upper-plateau sensitivity are checked. Entire spectral images on 7 August and 20 December are missing and remain unknown.

Dated OSM buildings identify BF1/BF2, steelshop and sinter. A company aerial diagram cross-checks broad layout; precise coke/casting/slag attribution remains unresolved. BF centroids are about 249 m apart. Buffered masks and one-pixel halos do not overlap, but that is not proof of independent thermal-process attribution. Interpreted vegetated references are not certified true negatives.

Competing features include B11/B12 median/q90/q95, both normalized SWIR orientations, hot fractions/connected areas, robust local z scores and controlled top-three excess. The primary rank-mean scan has no documentary-date inputs. BF1's strongest split is near 5 September; p=0.056 for four-view blocks and 0.122 for eight-view blocks. Controls change too, indicating seasonal/process confounding. Operating history was known to the analyst; month-level agreement is corroboration, not blind validation.

A fixed-emission two-state HMM avoids fitting a high-dimensional model to about 57 valid BF observations. Its probabilities depend on assumed emissions/dwell and describe optical anomalies. Persistent anomalies remain after the BF1 proxy decrease; absolute hot signatures cannot uniquely establish output. Nearest-view support is restricted to five days; longer unsupported spans use explicit uncertain scenario assumptions while observation tables remain null.

Crude steel is constrained by hot-metal capacity, operation probability, conditional load, scrap metallic-charge fraction, yield and daily downstream ceilings. Calendar denominators use 365/366 days. Low/base/high engineering settings and source IDs are in metadata/assumptions.yaml. A separate 1,000-draw assumed-prior simulation is supplementary, not calibrated uncertainty.

Joint BF sampling is usable on 57/73 dates, with median roughly 3 days and maximum roughly 10 days. Weekly provisional activity review and monthly scenario updates are plausible; retrospective HMM/change scans do not validate live alerts. Daytime optical images cannot establish night-only operations. Transfer requires local geometry, route/capacities and matched labels; EAF/DRI need different observation/process models.

Detailed scientific documentation: docs/ground_truth_assessment.md, docs/methods_and_assumptions.md, docs/validation.md and docs/provenance.md. Sources: metadata/sources.csv, production_history.csv, capacity_registry.csv, operational_events.csv, source_access.csv and licenses.md. Full copyrighted source documents and raw satellite images are excluded from the archive. Registration-gated polygons were not obtained or used. H1 imagery exists in the official catalogue, but a download probe returned HTTP 401; no H1 pixels or historical calibration are claimed.

## Reproduction and package checks

Tests include missingness, scaling, cloud semantics, alignment, normalized-index behavior, HMM evidence, metallic mass balance, zero/one/two-furnace behavior, asymmetric capacity, BOF ceilings, leap years and annual-label nonleakage. outputs/test_summary.json records the actual result. Figures are computed PNGs (300 dpi) plus editable SVGs. outputs/verification.json checks table consistency, PDF numbers and page count. The archive has a SHA-256 manifest and CRC validation.

```powershell
python scripts/check_clean_reproduction.py --archive outputs/submission.zip --data data
python -m qairbon_steel.cli package --config config.example.yaml
```

This reruns only extracted source, confirms the actual import location and compares eleven tables at numerical tolerance 1e-12. The same recorded dependency environment is reused; this is isolated-source reproduction, not a claim of bit-identical cross-platform graphics. Evidence is outputs/clean_reproduction.json. Earlier artifacts under output/ are superseded and excluded from the submission.
# Steel_production
