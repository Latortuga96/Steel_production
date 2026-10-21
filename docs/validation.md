# Validation evidence

test_summary.json and test_results.xml report the executed software checks. Synthetic tests verify implementation, not industrial accuracy. They address mask semantics, scaling, alignment, missingness, collocated hotspots, background subtraction, generic changes, state uncertainty, zero/one/two-BF mass balances, asymmetric capacities, bottlenecks, leap years and output-label leakage.

Actual-data evidence is in scene_qa.csv (asset/date clouds, nodata, coverage, exclusions), spatial_separability.csv, hotspot_persistence.csv, feature_ablation.csv, sensitivity.csv, temporal_checks.csv and confounding_checks.csv. Control changes are counterexamples, not a labelled false-positive rate: reference truth is unavailable. The HMM's persistent anomalies show a real limitation of interpreting heat as operation or output.

Documentary evaluation occurs after imagery-only results are serialized. Features/change functions have no event inputs. Annual output does not calibrate H2. No out-of-year metric is reported without matching satellite/production history. No monthly production or per-scene operation accuracy is identifiable from available labels.

Artifact consistency checks compare CSV/Parquet values, unknowns, six calendar months, scenario ordering/aggregation, physical ceilings, report page count and ZIP hashes/CRC. check_clean_reproduction.py extracts the archive, verifies the imported code comes from that directory, reruns against the immutable images and compares key numerical tables at 1e-12 tolerance. clean_reproduction.json is only valid following a successful rerun.

Collection intervals differ from valid-observation intervals, given separately for each asset and both BFs. Monthly gaps include edges. Retrospective HMM/change scanning cannot establish online latency. Recommended next evidence: operator monthly steel/hot-metal/scrap labels, dated capacities, full-year imagery, surveyed industrial controls and resolution/coverage-tested thermal or radar cross-checks. Evaluate sequential alerts and held-out sites before operational deployment. EAF/DRI require different observation/process models.
