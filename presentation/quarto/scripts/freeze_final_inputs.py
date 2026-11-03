"""Freeze derived project-run tables used by the final presentation.

Run the original analysis first, then:
python presentation/quarto/scripts/freeze_final_inputs.py --run outputs
No raw satellite pixels or downloaded source documents are copied.
"""

import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parents[1]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, default=ROOT / "outputs")
    args = parser.parse_args()
    run = args.run.resolve()
    out = HERE / "data/final"
    out.mkdir(parents=True, exist_ok=True)
    files = [
        "observations.csv",
        "scene_qa.csv",
        "imagery_only_changes.json",
        "temporal_checks.csv",
        "sensitivity.csv",
        "coverage.csv",
        "monthly_production.csv",
        "production_scenarios.csv",
    ]
    manifest = {
        "run": "Project run on the supplied July–December 2023 Sentinel-2 L2A images",
        "regenerate": [
            "python -m qairbon_steel.cli all --config config.example.yaml",
            "python presentation/quarto/scripts/freeze_final_inputs.py --run outputs",
        ],
        "derived_input_files": {},
        "code_sha256": {
            str(p.relative_to(ROOT)).replace("\\", "/"): digest(p)
            for p in sorted((ROOT / "qairbon_steel").glob("*.py"))
        },
        "assumptions_sha256": digest(ROOT / "metadata/assumptions.yaml"),
        "config_sha256": digest(ROOT / "config.example.yaml"),
    }
    for name in files:
        source = run / name
        target = out / ("project_" + name)
        target.write_bytes(source.read_bytes())
        manifest["derived_input_files"][target.name] = {
            "source": "analysis output: " + name,
            "sha256": digest(target),
        }
    compared = []
    for name in [
        "data_inventory.csv",
        "observations.csv",
        "monthly_activity.csv",
        "monthly_production.csv",
        "coverage.csv",
        "monthly_production_estimates.csv",
        "inferred_states.csv",
        "model_comparison.csv",
        "spatial_separability.csv",
        "feature_ablation.csv",
        "uncertainty_propagation.csv",
    ]:
        pd.testing.assert_frame_equal(
            pd.read_csv(run / name),
            pd.read_csv(ROOT / "outputs" / name),
            check_dtype=False,
            check_exact=False,
            rtol=1e-12,
            atol=1e-12,
        )
        compared.append(name)
    manifest["fresh_project_run_compared_with_existing_outputs"] = {
        "status": "passed"
        if run != ROOT / "outputs"
        else "same-directory snapshot; see clean_reproduction.json for independent rerun",
        "tables": compared,
        "rtol": 1e-12,
        "atol": 1e-12,
    }
    manifest["public_rerun"] = (
        "Existing committed public_rerun_observations.csv and summary retained; counts and medians recounted, pixel processing not rerun in this upgrade. Eight-block p=0.274 retained from prior table, not independently regenerated."
    )
    manifest["historical_backtest"] = "Reported only; W1/W2 detailed output tables are unavailable."
    (out / "source_manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Frozen {len(files)} derived files; {len(compared)} reproduced tables match.")


if __name__ == "__main__":
    main()
