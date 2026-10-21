"""Reproduce results from a source checkout in an empty temporary directory."""

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import pandas as pd

TABLES = [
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
]


def reproduce(source, data):
    """Copy source only, run the CLI, compare tables, then remove temporary files."""
    with tempfile.TemporaryDirectory(prefix="qairbon-repro-") as directory:
        clean = Path(directory).resolve()
        # Establish the deletion boundary before TemporaryDirectory cleans up.
        if clean.parent != Path(tempfile.gettempdir()).resolve():
            raise ValueError("Unexpected reproduction directory")
        files = [
            source / name
            for name in [".gitignore", "README.md", "pyproject.toml", "config.example.yaml"]
        ]
        for folder in ["qairbon_steel", "tests", "scripts", "metadata", "docs"]:
            files.extend(
                path
                for path in (source / folder).rglob("*")
                if path.is_file()
                and path.suffix in {".py", ".md", ".csv", ".json", ".geojson", ".yaml"}
            )
        for path in files:
            relative = path.relative_to(source)
            target = clean / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, target)

        probe = subprocess.check_output(
            [
                sys.executable,
                "-c",
                "from pathlib import Path; import qairbon_steel; print(Path(qairbon_steel.__file__).resolve())",
            ],
            cwd=clean,
            text=True,
        ).strip()
        if not Path(probe).is_relative_to(clean):
            raise RuntimeError(f"Imported source outside reproduction directory: {probe}")
        if (clean / "outputs").exists():
            raise RuntimeError("Reproduction must start without precomputed results")

        command = [
            sys.executable,
            "-m",
            "qairbon_steel.cli",
            "all",
            "--config",
            "config.example.yaml",
            "--data",
            str(data),
        ]
        result = subprocess.run(command, cwd=clean, capture_output=True, text=True)
        if result.returncode:
            raise RuntimeError(f"Reproduction failed:\n{result.stdout}\n{result.stderr}")
        for name in TABLES:
            original = pd.read_csv(source / "outputs" / name)
            rebuilt = pd.read_csv(clean / "outputs" / name)
            pd.testing.assert_frame_equal(
                original,
                rebuilt,
                check_exact=False,
                rtol=1e-12,
                atol=1e-12,
            )
        check = json.loads((clean / "outputs/verification.json").read_text(encoding="utf-8"))
        code_hashes = {
            str(path.relative_to(clean)).replace("\\", "/"): hashlib.sha256(
                path.read_bytes()
            ).hexdigest()
            for folder in ["qairbon_steel", "tests", "scripts"]
            for path in sorted((clean / folder).rglob("*.py"))
        }
        evidence = {
            "status": "passed",
            "environment": "same dependency environment; isolated source checkout",
            "source_import_verified": True,
            "started_without_outputs": True,
            "temporary_directory_removed": True,
            "source_code_sha256": code_hashes,
            "compared_tables": TABLES,
            "numeric_relative_tolerance": 1e-12,
            "tests_passed": check["tests_passed"],
            "report_pages": check["report_pages"],
        }
    return evidence


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--data", type=Path, default=Path("data"))
    args = parser.parse_args()
    source = args.source.resolve()
    evidence = reproduce(source, args.data.resolve())
    (source / "outputs/clean_reproduction.json").write_text(
        json.dumps(evidence, indent=2),
        encoding="utf-8",
    )
    print(
        f"Reproduction passed: {len(TABLES)} tables, "
        f"{evidence['tests_passed']} tests, {evidence['report_pages']}-page report."
    )


if __name__ == "__main__":
    main()
