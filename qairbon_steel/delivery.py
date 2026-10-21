"""Run tests, check result consistency and package source and deliverables."""

import json
import subprocess
import sys
import xml.etree.ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile

import numpy as np
import pandas as pd
from pypdf import PdfReader

from .common import fingerprint, write_json


def run_tests(config):
    root = config["_config_path"].parent
    target = config["output_dir"] / "test_results.xml"
    command = [sys.executable, "-m", "pytest", str(root / "tests"), "-q", f"--junitxml={target}"]
    result = subprocess.run(command, cwd=root, capture_output=True, text=True)
    print(result.stdout, flush=True)
    if result.returncode:
        raise RuntimeError(f"Automated tests failed:\n{result.stderr}\n{result.stdout}")
    suites = ET.parse(target).getroot()
    totals = {
        key: sum(int(s.get(key, 0)) for s in suites.iter("testsuite"))
        for key in ["tests", "failures", "errors", "skipped"]
    }
    write_json(config["output_dir"] / "test_summary.json", {"command": command, **totals})
    return totals


def verify(config):
    out = config["output_dir"]
    required = [
        "data_inventory.csv",
        "observations.csv",
        "monthly_activity.csv",
        "monthly_production.csv",
        "coverage.csv",
        "model_assumptions.json",
        "summary.json",
        "report.pdf",
        "evidence_ledger.csv",
        "blockers.json",
        "test_summary.json",
        "figures/site_map.png",
        "figures/swir_activity_timeseries.png",
        "figures/monthly_production.png",
        "figures/qa_sensitivity.png",
        "monthly_production_estimates.csv",
        "satellite_features.parquet",
        "satellite_features.csv",
        "inferred_states.csv",
        "scene_qa.csv",
        "assets.geojson",
        "spatial_separability.csv",
        "feature_ablation.csv",
        "model_comparison.csv",
        "calibration_assessment.json",
        "uncertainty_propagation.csv",
        "figures/model_comparison.png",
    ]
    missing = [name for name in required if not (out / name).is_file()]
    if missing:
        raise ValueError(f"Deliverables missing: {missing}")
    pages = len(PdfReader(out / "report.pdf").pages)
    if pages > 2 or pages < 1:
        raise ValueError(f"Report is {pages} pages; maximum is 2")
    summary = json.loads((out / "summary.json").read_text(encoding="utf-8"))
    provenance = json.loads((out / "model_assumptions.json").read_text(encoding="utf-8"))
    root = config["_config_path"].parent
    for name, digest in provenance["source_code_sha256"].items():
        assert fingerprint(root / "qairbon_steel" / name) == digest, (
            f"Stale analysis source: {name}"
        )
    assert fingerprint(config["_config_path"]) == provenance["config_sha256"], "Stale configuration"
    for name, digest in provenance["evidence_files_sha256"].items():
        assert fingerprint(root / "metadata" / name) == digest, f"Stale evidence file: {name}"
    tests = json.loads((out / "test_summary.json").read_text(encoding="utf-8"))
    inventory = pd.read_csv(out / "data_inventory.csv")
    obs = pd.read_csv(out / "observations.csv")
    activity = pd.read_csv(out / "monthly_activity.csv")
    monthly = pd.read_csv(out / "monthly_production.csv")
    details = pd.read_csv(out / "production_scenarios.csv")
    expected = pd.date_range("2023-07-01", periods=6, freq="MS").strftime("%Y-%m").tolist()
    if monthly.month.tolist() != expected:
        raise ValueError("Six production months missing or unordered")
    assert set(monthly.method) == {"scenario"}
    assert (monthly.low_tonnes <= monthly.estimate_tonnes).all()
    assert (monthly.estimate_tonnes <= monthly.high_tonnes).all()
    assert obs.loc[~obs.usable, "hot_detected"].isna().all()
    assert obs.loc[~obs.usable, "topk_background_excess"].isna().all()
    assert len(obs) == summary["scene_count"] * len(summary["facilities"])
    assert len(inventory) == summary["raster_count"]
    assert not obs.duplicated(["acquisition", "facility"]).any()
    for unit in summary["facilities"]:
        assert activity[activity.facility == unit].month.tolist() == expected
    p = summary["production"]
    assert np.isclose(monthly.estimate_tonnes.sum(), p["base_h2_tonnes"])
    for scenario, key in [
        ("low", "low_h2_tonnes"),
        ("base", "base_h2_tonnes"),
        ("high_no_bf1_reduction", "high_h2_tonnes"),
    ]:
        assert np.isclose(details[details.scenario == scenario].crude_steel_tonnes.sum(), p[key])
    assert (details.crude_steel_tonnes <= details.steelshop_ceiling_tonnes + 1e-7).all()
    for r in monthly.itertuples():
        d = obs[obs.facility.isin(["bf1", "bf2"]) & obs.date.str.startswith(r.month)]
        assert r.observation_count == int(d.groupby("date").usable.all().sum())
    assert tests["failures"] == 0 and tests["errors"] == 0 and tests["tests"] >= 1
    parquet = pd.read_parquet(out / "satellite_features.parquet")
    csv_features = pd.read_csv(out / "satellite_features.csv")
    csv_features["hot_detected"] = csv_features.hot_detected.astype("boolean")
    pd.testing.assert_frame_equal(
        parquet, csv_features, check_dtype=False, check_exact=False, rtol=1e-12
    )
    estimates = pd.read_csv(out / "monthly_production_estimates.csv")
    assert estimates.month.tolist() == expected
    for name in [
        "days",
        "site_capacity_tpy",
        "capacity_source_id",
        "asset_state_probs",
        "observed_swir_activity",
        "valid_scenes",
        "cloud_gap_days",
        "estimated_utilization_low",
        "estimated_utilization_central",
        "estimated_utilization_high",
        "estimated_steel_tonnes_low",
        "estimated_steel_tonnes_central",
        "estimated_steel_tonnes_high",
        "estimate_type",
        "calibration_status",
        "assumptions",
        "qa_flags",
    ]:
        assert name in estimates
    assert (estimates.estimated_steel_tonnes_low <= estimates.estimated_steel_tonnes_central).all()
    assert (estimates.estimated_steel_tonnes_central <= estimates.estimated_steel_tonnes_high).all()
    assert estimates.valid_scenes.tolist() == monthly.observation_count.tolist()
    models = pd.read_csv(out / "model_comparison.csv")
    central = models[(models.model == "M1_split") & (models.scenario == "central")]
    np.testing.assert_allclose(central.crude_steel_tonnes, estimates.estimated_steel_tonnes_central)
    bounded = models[models.steelshop_ceiling_tonnes.notna()]
    assert (bounded.crude_steel_tonnes <= bounded.steelshop_ceiling_tonnes + 1e-7).all()
    states = pd.read_csv(out / "inferred_states.csv")
    assert states.loc[states.optical_state == "unknown", "high_anomaly_probability"].isna().all()
    assert states.high_anomaly_probability.dropna().between(0, 1).all()
    report_text = "".join(page.extract_text() for page in PdfReader(out / "report.pdf").pages)
    for value in estimates.estimated_steel_tonnes_central:
        assert f"{value:,.0f}" in report_text
    result = {
        "report_pages": pages,
        "tests_passed": tests["tests"],
        "failures": 0,
        "acquisitions": summary["scene_count"],
        "inventory_rows": len(inventory),
        "facility_observations": len(obs),
        "monthly_production_rows": len(monthly),
        "consistency_checks": "passed",
        "report_sha256": fingerprint(out / "report.pdf"),
        "sensitivity_fits": summary["sensitivity_fits"],
        "scientific_limit": "No independent monthly tonnage accuracy or blind event validation is claimed.",
    }
    write_json(out / "verification.json", result)
    return result


def package(config):
    root = config["_config_path"].parent
    out = config["output_dir"]
    verify(config)
    entries = []
    for name in [
        ".gitignore",
        "README.md",
        "pyproject.toml",
        "config.example.yaml",
    ]:
        path = root / name
        if path.is_file():
            entries.append((path, name))
    for folder, extensions in [
        ("qairbon_steel", {".py"}),
        ("tests", {".py"}),
        ("scripts", {".py"}),
        ("metadata", {".csv", ".yaml", ".geojson", ".json", ".md"}),
        ("docs", {".md"}),
    ]:
        for path in sorted((root / folder).rglob("*")):
            if path.is_file() and path.suffix in extensions:
                entries.append((path, str(path.relative_to(root)).replace("\\", "/")))
    allowed = {".csv", ".json", ".png", ".svg", ".pdf", ".xml", ".parquet", ".geojson"}
    for path in sorted(out.rglob("*")):
        if (
            path.is_file()
            and path.suffix in allowed
            and path.name not in ["package_manifest.json", "run_failure.json"]
        ):
            entries.append((path, "outputs/" + str(path.relative_to(out)).replace("\\", "/")))
    manifest = [
        {"path": name, "bytes": path.stat().st_size, "sha256": fingerprint(path)}
        for path, name in entries
    ]
    write_json(out / "package_manifest.json", manifest)
    entries.append((out / "package_manifest.json", "outputs/package_manifest.json"))
    archive = out / "submission.zip"
    with ZipFile(archive, "w", ZIP_DEFLATED) as z:
        for path, name in entries:
            z.write(path, name)
    with ZipFile(archive) as z:
        if z.testzip():
            raise ValueError("ZIP CRC validation failed")
        assert not any(
            n.startswith("data/") or n.endswith(".tif") or ".venv" in n for n in z.namelist()
        )
    return {
        "path": str(archive),
        "file_count": len(entries),
        "bytes": archive.stat().st_size,
        "sha256": fingerprint(archive),
    }
