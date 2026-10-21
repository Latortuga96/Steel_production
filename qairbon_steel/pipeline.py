"""Run the image audit, feature extraction, inference and scenario comparison."""

import importlib.metadata
import platform
from datetime import datetime, timezone

import pandas as pd
import yaml

from .common import fingerprint, write_json
from .diagnostics import (
    confounding_checks,
    documentary_comparison,
    feature_ablation,
    run_sensitivity,
    temporal_checks,
    write_blockers,
)
from .features import extract
from .inventory import validate_data
from .models import compare_models
from .plotting import (
    activity_figure,
    extended_figures,
    map_figures,
    production_figure,
    report_figures,
    sensitivity_figure,
)
from .preprocess import load_facilities, load_scenes, mask_evidence
from .production import build_production
from .spatial import hotspot_persistence, separability
from .states import infer_states
from .temporal import coverage, detect_change, monthly_activity


def execute(config):
    out = config["output_dir"]
    stages = []

    def stage(number, note):
        stages.append(
            {
                "stage": number,
                "completed_utc": datetime.now(timezone.utc).isoformat(),
                "evidence": note,
            }
        )
        write_json(out / "run_status.json", {"status": "running", "stages_completed": stages})
        print(f"Stage {number}: {note}", flush=True)

    inventory, audit = validate_data(config)
    stage(0, f"Audited {audit['raster_records']} rasters / {audit['acquisitions']} acquisitions")
    facilities = load_facilities(config["facilities"])
    scenes = load_scenes(config, facilities)
    separability(scenes, facilities, config)
    mask_evidence(scenes, config)
    geometry_qa = []
    for unit, feature in facilities.items():
        props = feature["properties"]
        geometry_qa.append(
            {
                "facility": unit,
                "centroid_longitude": props["centroid_lon"],
                "centroid_latitude": props["centroid_lat"],
                "geometry_date": props["geometry_date"],
                "confidence": props["confidence"],
                "roi_grid_pixels": int(scenes[0].masks[unit].sum()),
                "annular_background_grid_pixels": int(scenes[0].backgrounds[unit].sum()),
                "source_url": props["source_url"],
                "historical_status": props["historical_status"],
            }
        )
    pd.DataFrame(geometry_qa).to_csv(out / "facility_qa.csv", index=False)
    map_figures(scenes, facilities, config)
    stage(1, "Historical facility footprints, empirical mask check and sample QA quicklooks saved")
    observations = extract(scenes, config)
    observations.to_csv(out / "observations.csv", index=False)
    observations.to_csv(out / "satellite_features.csv", index=False)
    observations.to_parquet(out / "satellite_features.parquet", index=False)
    observations[
        [
            "acquisition",
            "date",
            "facility",
            "roi_pixel_count",
            "clear_pixel_count",
            "clear_fraction",
            "usable",
            "cloud_fraction",
            "nodata_fraction",
            "out_of_footprint_fraction",
            "upper_plateau_count",
            "bright_cloud_fraction",
            "qa_flags",
        ]
    ].to_csv(out / "scene_qa.csv", index=False)
    hotspot_persistence(scenes, config)
    states = infer_states(observations, config["states"])
    states.to_csv(out / "inferred_states.csv", index=False)
    ablations = feature_ablation(scenes, observations, config)
    changes = {}
    profiles = []
    for unit in facilities:
        fit, profile = detect_change(
            observations[observations.facility == unit],
            config["temporal"]["primary_feature"],
            config["temporal"],
        )
        changes[unit] = fit
        if not profile.empty:
            profile["facility"] = unit
            profiles.append(profile)
    pd.concat(profiles, ignore_index=True).to_csv(
        out / "change_profiles.csv", index=False
    ) if profiles else pd.DataFrame().to_csv(out / "change_profiles.csv", index=False)
    # Freeze this result before any documentary comparison/production stage.
    freeze = {
        "config_sha256": fingerprint(config["_config_path"]),
        "facility_sha256": fingerprint(config["facilities"]),
        "prior_knowledge": "Operating history was known to the analyst; date-independent fit, not blind validation.",
        "results": changes,
    }
    write_json(out / "imagery_only_changes.json", freeze)
    activity = monthly_activity(observations, config)
    activity.to_csv(out / "monthly_activity.csv", index=False)
    stage(2, "Two-sided imagery-only changes frozen, with no event-date fit inputs")
    documentary = documentary_comparison(changes, config)
    write_json(out / "documentary_comparison.json", documentary)
    assumptions = yaml.safe_load(config["assumptions"].read_text(encoding="utf-8"))
    sensitivity = run_sensitivity(scenes, facilities, config)
    sensitivity.to_csv(out / "sensitivity.csv", index=False)
    checks = temporal_checks(observations, config)
    checks.to_csv(out / "temporal_checks.csv", index=False)
    confounding_checks(observations, config).to_csv(out / "confounding_checks.csv", index=False)
    coverage_frame = coverage(observations)
    coverage_frame.to_csv(out / "coverage.csv", index=False)
    stage(3, "Image sensitivity, temporal checks and observation coverage computed")
    monthly, details, tornado, production = build_production(
        assumptions, changes, sensitivity, activity, config, observations
    )
    monthly.to_csv(out / "monthly_production.csv", index=False)
    state_monthly = compare_models(states, observations, assumptions, config)
    details.to_csv(out / "production_scenarios.csv", index=False)
    tornado.to_csv(out / "production_sensitivity.csv", index=False)
    write_json(out / "production_summary.json", production)
    model_assumptions = {
        "config": {k: v for k, v in config.items() if not k.startswith("_")},
        "engineering_assumptions": assumptions,
        "source_of_parameters": str(config["assumptions"]),
        "external_event_dates_enter_fit": False,
        "true_blind_validation": False,
        "annual_output_used_for_calibration": False,
        "config_sha256": fingerprint(config["_config_path"]),
        "facilities_sha256": fingerprint(config["facilities"]),
        "assumptions_sha256": fingerprint(config["assumptions"]),
        "references_sha256": fingerprint(config["references"]),
        "evidence_files_sha256": {
            p.name: fingerprint(p)
            for p in sorted((config["_config_path"].parent / "metadata").glob("*"))
            if p.is_file()
        },
        "source_code_sha256": {
            p.name: fingerprint(p)
            for p in sorted((config["_config_path"].parent / "qairbon_steel").glob("*.py"))
        },
        "sensor_grid": "Supplied geographic B12 grid; average for continuous bands; nearest-neighbour CM; metric UTM buffers.",
        "uncertainty": "Low/base/high conditional scenarios, not probability intervals.",
    }
    write_json(out / "model_assumptions.json", model_assumptions)
    blockers = write_blockers(config)
    activity_figure(observations, changes, config, documentary)
    production_figure(monthly, config)
    sensitivity_figure(sensitivity, tornado, config)
    report_figures(scenes, facilities, observations, changes, config)
    extended_figures(states, state_monthly, config)
    annual = assumptions["annual_plausibility"]["crude_steel_2023_tonnes"]
    annual_check = (
        details.groupby("scenario").crude_steel_tonnes.sum().reset_index(name="h2_scenario_tonnes")
    )
    annual_check["annual_reported_tonnes"] = annual
    annual_check["h1_output_implied_by_annual_context"] = annual - annual_check.h2_scenario_tonnes
    annual_check["note"] = (
        "Context only; high H2 stress can leave implausibly little H1 output. Not used to fit or truncate scenarios."
    )
    annual_check.to_csv(out / "annual_plausibility.csv", index=False)
    packages = [
        "numpy",
        "pandas",
        "rasterio",
        "scipy",
        "shapely",
        "matplotlib",
        "PyYAML",
        "reportlab",
        "pypdf",
        "Pillow",
        "pytest",
        "pyarrow",
    ]
    write_json(
        out / "environment.json",
        {
            "python": platform.python_version(),
            "packages": {p: importlib.metadata.version(p) for p in packages},
        },
    )
    summary = {
        "scene_count": len(scenes),
        "raster_count": len(inventory),
        "facilities": list(facilities),
        "bf1_change": changes["bf1"],
        "bf2_change": changes["bf2"],
        "production": production,
        "coverage": coverage_frame.to_dict(orient="records"),
        "sensitivity_fits": len(sensitivity),
        "blockers": blockers,
        "documentary_comparison": documentary,
        "primary_regime_h2_tonnes": float(state_monthly.estimated_steel_tonnes_central.sum()),
        "feature_ablation_fits": len(ablations),
    }
    write_json(out / "summary.json", summary)
    stage(
        4,
        "Production scenarios, model comparisons and figures saved",
    )
    write_json(
        out / "run_status.json",
        {"status": "analysis_complete_report_and_package_pending", "stages_completed": stages},
    )
    return summary
