"""Geometric separability and repeated-location evidence on the actual SWIR grid."""

from copy import deepcopy

import numpy as np
import pandas as pd
from rasterio.warp import transform_geom
from scipy.ndimage import binary_dilation, shift
from shapely.geometry import shape

from .common import write_json
from .preprocess import masks_for_grid, pixel_quality


def separability(scenes, facilities, config):
    first = scenes[0]
    metric = {
        u: shape(transform_geom("EPSG:4326", "EPSG:32631", facilities[u]["geometry"]))
        for u in ["bf1", "bf2"]
    }
    a, b = metric.values()
    rows = []
    for buffer in config["sensitivity"]["buffers_m"]:
        masks, _ = masks_for_grid(
            type(
                "Grid",
                (),
                {"crs": first.crs, "shape": first.cm.shape, "transform": first.transform},
            )(),
            facilities,
            config["features"],
            buffer,
        )
        m1, m2 = masks["bf1"], masks["bf2"]
        rows.append(
            {
                "buffer_m": buffer,
                "centroid_distance_m": a.centroid.distance(b.centroid),
                "building_edge_distance_m": a.distance(b),
                "bf1_pixels": int(m1.sum()),
                "bf2_pixels": int(m2.sum()),
                "shared_pixels": int((m1 & m2).sum()),
                "one_pixel_halo_shared": int((binary_dilation(m1) & binary_dilation(m2)).sum()),
                "interpretation": "Independent extraction supports are testable; no proof of optical point-spread isolation or correct process attribution.",
            }
        )
    frame = pd.DataFrame(rows)
    frame.to_csv(config["output_dir"] / "spatial_separability.csv", index=False)
    collection = {"type": "FeatureCollection", "features": []}
    for unit, feature in facilities.items():
        feature = deepcopy(feature)
        feature["properties"]["geometry_accuracy"] = (
            "OSM building footprint; absolute accuracy not surveyed; +/-1 supplied-grid pixel tested"
        )
        feature["properties"]["diagram_crosscheck"] = (
            "Company 2025 dossier p.6 industrial layout; 2023 RGB checked; no historical precision inferred"
        )
        collection["features"].append(feature)
    write_json(config["output_dir"] / "assets.geojson", collection)
    return frame


def hotspot_persistence(scenes, config):
    rows = []
    for unit in scenes[0].masks:
        for scene in scenes:
            qa = pixel_quality(scene, config["preprocess"])
            good = scene.masks[unit] & qa["clear"]
            if good.sum() / scene.masks[unit].sum() < config["features"]["min_clear_fraction"]:
                continue
            hot = (scene.bands["B12"] > config["features"]["b12_threshold"]) & (
                scene.bands["B12"] - scene.bands["B11"]
                > config["features"]["swir_difference_threshold"]
            )
            # Grid transforms differ slightly by scene. Record locations in metric
            # 20 m bins rather than summing nominal row/column positions across grids.
            yy, xx = np.where(good)
            x, y = scene.transform * (xx + 0.5, yy + 0.5)
            from rasterio.warp import transform

            mx, my = transform(scene.crs, "EPSG:32631", x.tolist(), y.tolist())
            for col, row, is_hot in zip(mx, my, hot[good]):
                rows.append(
                    {
                        "facility": unit,
                        "x_bin_m": 20 * int(col // 20),
                        "y_bin_m": 20 * int(row // 20),
                        "acquisition": scene.acquisition,
                        "hot": int(is_hot),
                    }
                )
    frame = pd.DataFrame(rows)
    if frame.empty:
        return
    # Multiple cells can fall in a bin; one acquisition is one opportunity.
    by_scene = frame.groupby(
        ["facility", "x_bin_m", "y_bin_m", "acquisition"], as_index=False
    ).hot.max()
    result = (
        by_scene.groupby(["facility", "x_bin_m", "y_bin_m"])
        .hot.agg(["count", "sum", "mean"])
        .reset_index()
    )
    result.columns = [
        "facility",
        "x_bin_m",
        "y_bin_m",
        "clear_acquisitions",
        "hot_acquisitions",
        "hot_fraction",
    ]
    result.to_csv(config["output_dir"] / "hotspot_persistence.csv", index=False)


def shifted_scenes(scenes, dx, dy):
    """One supplied-grid pixel geolocation stress, no spectral interpolation."""
    from dataclasses import replace

    return [
        replace(
            s,
            masks={
                u: shift(m.astype(float), (dy, dx), order=0, mode="constant", cval=0) > 0
                for u, m in s.masks.items()
            },
            backgrounds={
                u: shift(m.astype(float), (dy, dx), order=0, mode="constant", cval=0) > 0
                for u, m in s.backgrounds.items()
            },
        )
        for s in scenes
    ]
