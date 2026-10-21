"""Configuration, portable JSON and immutable input fingerprints."""

import json
from hashlib import sha256
from pathlib import Path

import numpy as np
import yaml


def json_safe(value):
    if isinstance(value, dict):
        return {str(k): json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_safe(v) for v in value]
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (float, np.floating)):
        return float(value) if np.isfinite(value) else None
    if isinstance(value, np.bool_):
        return bool(value)
    if isinstance(value, Path):
        return str(value)
    return value


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(json_safe(value), indent=2, allow_nan=False), encoding="utf-8")


def fingerprint(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def load_config(path, data=None, output=None):
    path = Path(path).resolve()
    config = yaml.safe_load(path.read_text(encoding="utf-8"))
    mask = config["preprocess"]
    if {mask["clear_value"], mask["cloud_value"]} != {0, 1}:
        raise ValueError("Binary cloud and clear values must be distinct 0/1 values")
    if not 0 < config["features"]["min_clear_fraction"] <= 1:
        raise ValueError("Minimum clear fraction must be in (0,1]")
    for key in ["data_dir", "output_dir", "facilities", "assumptions", "references"]:
        config[key] = (path.parent / config[key]).resolve()
    if data:
        config["data_dir"] = Path(data).resolve()
    if output:
        config["output_dir"] = Path(output).resolve()
    config["_config_path"] = path
    return config
