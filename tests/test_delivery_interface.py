import json
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

from qairbon_steel.common import load_config


def test_cli_missing_data_fails_without_creating_observations(tmp_path):
    root = Path(__file__).parents[1]
    out = tmp_path / "outputs"
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "qairbon_steel.cli",
            "run",
            "--config",
            str(root / "config.example.yaml"),
            "--data",
            str(tmp_path / "absent"),
            "--output",
            str(out),
        ],
        cwd=root,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 2
    assert "Required satellite folder is missing" in result.stderr
    assert json.loads((out / "run_failure.json").read_text())["status"] == "failed"
    assert not (out / "observations.csv").exists() and not (out / "report.pdf").exists()


def test_inconsistent_mask_semantics_rejected(tmp_path):
    root = Path(__file__).parents[1]
    config = yaml.safe_load((root / "config.example.yaml").read_text())
    config["preprocess"]["cloud_value"] = 0
    config["preprocess"]["clear_value"] = 0
    path = tmp_path / "bad.yaml"
    path.write_text(yaml.safe_dump(config))
    with pytest.raises(ValueError, match="distinct"):
        load_config(path)
