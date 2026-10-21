"""Inventory every supplied band and validate acquisition metadata."""

import json

import numpy as np
import pandas as pd
import rasterio
from rasterio.warp import transform_bounds

from .common import fingerprint, write_json

BANDS = ["B01", "B02", "B03", "B04", "B05", "B06", "B07", "B08", "B8A", "B09", "B11", "B12", "CM"]
# Sensor specifications, distinct from the supplied geographic pixel spacing.
NATIVE_M = {b: 20 for b in BANDS}
NATIVE_M.update({b: 10 for b in ["B02", "B03", "B04", "B08"]})
NATIVE_M.update({"B01": 60, "B09": 60, "CM": None})


def discover(config):
    root = config["data_dir"]
    if not root.is_dir():
        raise FileNotFoundError(
            f"Required satellite folder is missing: {root}. No real observations can be claimed."
        )
    folders = []
    for folder in sorted(root.iterdir()):
        if not folder.is_dir():
            continue
        try:
            date = pd.to_datetime(folder.name, format="%Y%m%dT%H%M%S")
        except ValueError:
            continue
        if pd.Timestamp(config["start"]) <= date < pd.Timestamp(config["end_exclusive"]):
            folders.append(folder)
    if not folders:
        raise ValueError("No acquisitions in the requested July-December 2023 interval")
    return folders


def validate_data(config):
    out = config["output_dir"]
    out.mkdir(parents=True, exist_ok=True)
    rows, issues = [], []
    folders = discover(config)
    for folder in folders:
        actual = {p.stem for p in folder.glob("*.tif")}
        reference_path = folder / "B12.tif"
        try:
            with rasterio.open(reference_path) as ref:
                reference_bounds = ref.bounds
                reference_crs = ref.crs
        except (rasterio.errors.RasterioError, FileNotFoundError):
            reference_bounds = None
            reference_crs = None
        for band in BANDS:
            path = folder / f"{band}.tif"
            row = {
                "acquisition": folder.name,
                "date": pd.to_datetime(folder.name, format="%Y%m%dT%H%M%S").isoformat(),
                "band": band,
                "relative_path": str(path.relative_to(config["data_dir"])),
                "native_sensor_resolution_m": NATIVE_M[band],
            }
            if not path.is_file():
                rows.append({**row, "status": "missing"})
                issues.append(f"{folder.name}: missing {band}")
                continue
            try:
                with rasterio.open(path) as src:
                    a = src.read(1)
                    valid = np.isfinite(a)
                    if band != "CM" and src.nodata is not None and np.isfinite(src.nodata):
                        valid &= a != src.nodata
                    values = a[valid]
                    q = (
                        np.quantile(values, [0, 0.01, 0.5, 0.99, 1])
                        if len(values)
                        else [np.nan] * 5
                    )
                    lat = (src.bounds.top + src.bounds.bottom) / 2
                    geographic = src.crs is not None and src.crs.is_geographic
                    row.update(
                        status="ok" if len(values) else "empty",
                        width=src.width,
                        height=src.height,
                        crs=str(src.crs),
                        transform=json.dumps(list(src.transform)[:6]),
                        bounds=json.dumps(list(src.bounds)),
                        dtype=src.dtypes[0],
                        nodata=str(src.nodata),
                        pixel_size_x=src.res[0],
                        pixel_size_y=src.res[1],
                        approximate_pixel_width_m=src.res[0] * 111320 * np.cos(np.deg2rad(lat))
                        if geographic
                        else src.res[0],
                        approximate_pixel_height_m=src.res[1] * 111132
                        if geographic
                        else src.res[1],
                        finite_fraction=float(valid.mean()),
                        minimum=q[0],
                        q01=q[1],
                        median=q[2],
                        q99=q[3],
                        maximum=q[4],
                        metadata_scale=src.scales[0],
                        metadata_offset=src.offsets[0],
                        mask_values=json.dumps(np.unique(a).tolist()) if band == "CM" else "",
                        sha256=fingerprint(path),
                    )
                    if (
                        reference_bounds is not None
                        and src.crs is not None
                        and reference_crs is not None
                    ):
                        left, bottom, right, top = transform_bounds(
                            src.crs, reference_crs, *src.bounds
                        )
                        overlap = max(
                            0, min(right, reference_bounds.right) - max(left, reference_bounds.left)
                        ) * max(
                            0, min(top, reference_bounds.top) - max(bottom, reference_bounds.bottom)
                        )
                        reference_area = (reference_bounds.right - reference_bounds.left) * (
                            reference_bounds.top - reference_bounds.bottom
                        )
                        row["bbox_overlap_with_b12_fraction"] = overlap / reference_area
                        if overlap <= 0:
                            issues.append(f"{folder.name}/{band}: geometry does not overlap B12")
                    if src.crs is None or src.count != 1:
                        issues.append(f"{folder.name}/{band}: missing CRS or unexpected band count")
                    if band == "CM" and not set(np.unique(a)).issubset({0, 1}):
                        issues.append(f"{folder.name}: nonbinary cloud mask")
                    if band != "CM" and not len(values):
                        issues.append(
                            f"{folder.name}/{band}: entirely missing pixels (reject observation)"
                        )
            except rasterio.errors.RasterioError as exc:
                row["status"] = "corrupt"
                issues.append(f"{folder.name}/{band}: unreadable raster: {exc}")
            rows.append(row)
        if actual - set(BANDS):
            issues.append(f"{folder.name}: unexpected rasters {sorted(actual - set(BANDS))}")
    frame = pd.DataFrame(rows)
    frame.to_csv(out / "data_inventory.csv", index=False)
    fatal = frame.status.isin(["missing", "corrupt"]).any() or any(
        "missing CRS" in i or "nonbinary" in i or "does not overlap" in i for i in issues
    )
    summary = {
        "acquisitions": len(folders),
        "raster_records": len(rows),
        "fatal": bool(fatal),
        "issues": issues,
        "cloud_clear_value": config["preprocess"]["clear_value"],
        "cloud_cloud_value": config["preprocess"]["cloud_value"],
        "semantics_evidence": "CM=1 is empirically brighter in B02; validate with mask_semantics.csv and quicklooks. CM nodata is ignored.",
        "resolution_note": "Native sensor specifications are separate from resampled GeoTIFF spacing; no native detail is restored.",
    }
    write_json(out / "input_validation.json", summary)
    if fatal:
        raise ValueError("Fatal input issues; see data_inventory.csv and input_validation.json")
    return frame, summary
