"""Align bands to the supplied SWIR grid and identify usable pixels."""

import json
from dataclasses import dataclass

import numpy as np
import pandas as pd
import rasterio
from rasterio.features import geometry_mask
from rasterio.warp import Resampling, reproject, transform_geom
from scipy.ndimage import binary_dilation, binary_erosion
from shapely.geometry import mapping, shape

from .inventory import discover


def scale_reflectance(array, setting="auto", offset=0.0, nodata=None):
    a = np.asarray(array, dtype=float).copy()
    if nodata is not None and np.isfinite(nodata):
        a[a == nodata] = np.nan
    valid = a[np.isfinite(a)]
    if setting == "auto":
        if not len(valid):
            return a, "empty"
        q99 = np.quantile(valid, 0.99)
        if np.issubdtype(array.dtype, np.integer) and q99 > 2:
            raise ValueError(
                "Integer reflectance needs explicit scale and metadata offset; auto will not guess a 2023 raw-DN offset."
            )
        if q99 > 5:
            raise ValueError(
                "Radiometric units are ambiguous; set documented reflectance_scale explicitly"
            )
        scale = 1.0
    else:
        scale = float(setting)
        if scale <= 0:
            raise ValueError("Reflectance scale multiplier must be positive")
    return a * scale + offset, f"multiplier={scale:g}; offset={offset:g}"


def align(path, reference, config, categorical=False):
    with rasterio.open(path) as src:
        raw = src.read(1)
        if categorical:
            source = raw.astype(float)  # Ignore misleading CM nodata=0.
            nodata = None
        else:
            source, _ = scale_reflectance(
                raw, config["reflectance_scale"], config["reflectance_offset"], src.nodata
            )
            nodata = np.nan
        if (
            src.crs == reference.crs
            and src.shape == reference.shape
            and src.transform == reference.transform
        ):
            return source
        dest = np.full(reference.shape, np.nan, dtype=float)
        reproject(
            source,
            dest,
            src_transform=src.transform,
            src_crs=src.crs,
            src_nodata=nodata,
            dst_transform=reference.transform,
            dst_crs=reference.crs,
            dst_nodata=np.nan,
            resampling=Resampling.nearest if categorical else Resampling.average,
        )
        return dest


@dataclass
class Scene:
    acquisition: str
    date: str
    bands: dict
    cm: np.ndarray
    transform: object
    crs: object
    bounds: object
    masks: dict
    backgrounds: dict


def load_facilities(path):
    collection = json.loads(path.read_text(encoding="utf-8"))
    result = {f["properties"]["facility"]: f for f in collection["features"]}
    for unit, feature in result.items():
        polygon = shape(feature["geometry"])
        if polygon.is_empty or not polygon.is_valid:
            raise ValueError(f"Invalid facility geometry: {unit}")
    return result


def masks_for_grid(reference, facilities, features_config, buffer_override=None):
    metric = {
        u: shape(transform_geom("EPSG:4326", "EPSG:32631", f["geometry"]))
        for u, f in facilities.items()
    }

    def raster_mask(geom):
        return geometry_mask(
            [transform_geom("EPSG:32631", reference.crs, mapping(geom))],
            reference.shape,
            reference.transform,
            invert=True,
            all_touched=False,
        )

    industrial_exclusion = np.zeros(reference.shape, dtype=bool)
    for unit, geom in metric.items():
        if facilities[unit]["properties"]["role"] == "industrial":
            industrial_exclusion |= raster_mask(geom.buffer(60))
    masks, backgrounds = {}, {}
    for unit, geom in metric.items():
        props = facilities[unit]["properties"]
        margin = (
            (features_config["buffer_m"] if buffer_override is None else buffer_override)
            if unit in ["bf1", "bf2"]
            else props["buffer_m"]
        )
        roi = raster_mask(geom.buffer(margin))
        if not roi.any():
            raise ValueError(f"{unit} has no pixel centres on the SWIR grid")
        ring = geom.buffer(features_config["background_outer_m"]).difference(
            geom.buffer(features_config["background_inner_m"])
        )
        masks[unit] = roi
        backgrounds[unit] = raster_mask(ring) & ~industrial_exclusion & ~roi
    return masks, backgrounds


def load_scenes(config, facilities, buffer_override=None):
    scenes = []
    for folder in discover(config):
        with rasterio.open(folder / "B12.tif") as ref:
            bands = {
                band: align(folder / f"{band}.tif", ref, config["preprocess"])
                for band in ["B02", "B03", "B04", "B8A", "B11", "B12"]
            }
            cm = align(folder / "CM.tif", ref, config["preprocess"], categorical=True)
            masks, backgrounds = masks_for_grid(
                ref, facilities, config["features"], buffer_override
            )
            scenes.append(
                Scene(
                    folder.name,
                    pd.to_datetime(folder.name, format="%Y%m%dT%H%M%S").isoformat(),
                    bands,
                    cm,
                    ref.transform,
                    ref.crs,
                    ref.bounds,
                    masks,
                    backgrounds,
                )
            )
    return scenes


def pixel_quality(scene, config):
    b = scene.bands
    finite = np.logical_and.reduce([np.isfinite(a) for a in b.values()]) & np.isfinite(scene.cm)
    outlier = np.logical_or.reduce(
        [(a < -0.1) | (a > config["max_valid_reflectance"]) for a in b.values()]
    )
    plateau = (b["B12"] >= config["upper_plateau_flag"]) | (
        b["B11"] >= config["upper_plateau_flag"]
    )
    bright = (b["B02"] > config["bright_cloud_threshold"]) & (
        b["B8A"] > config["bright_cloud_threshold"]
    )
    cloudy = (scene.cm == config["cloud_value"]) | bright
    if config["cloud_buffer_pixels"]:
        cloudy = binary_dilation(cloudy, iterations=config["cloud_buffer_pixels"])
    footprint = finite
    if config["footprint_edge_pixels"]:
        footprint = binary_erosion(
            footprint, iterations=config["footprint_edge_pixels"], border_value=0
        )
    clear = footprint & ~outlier & ~cloudy
    if config["exclude_upper_plateau"]:
        clear &= ~plateau
    with np.errstate(divide="ignore", invalid="ignore"):
        ndwi = (b["B03"] - b["B8A"]) / (b["B03"] + b["B8A"])
    water = (ndwi > 0.15) & (b["B8A"] < 0.12)
    return {
        "finite": finite,
        "clear": clear,
        "cloud": cloudy,
        "bright": bright,
        "outlier": outlier,
        "plateau": plateau,
        "water": water,
        "footprint": footprint,
    }


def mask_evidence(scenes, config):
    rows = []
    for scene in scenes:
        for value in [0, 1]:
            valid = (scene.cm == value) & np.isfinite(scene.bands["B02"])
            rows.append(
                {
                    "acquisition": scene.acquisition,
                    "mask_value": value,
                    "pixel_count": int(valid.sum()),
                    "blue_median": float(np.median(scene.bands["B02"][valid]))
                    if valid.any()
                    else np.nan,
                }
            )
    pd.DataFrame(rows).to_csv(config["output_dir"] / "mask_semantics.csv", index=False)
