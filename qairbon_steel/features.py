"""Extract SWIR distributions, local anomalies and hotspot geometry."""

import numpy as np
import pandas as pd
from rasterio.warp import transform
from scipy.ndimage import label

from .preprocess import pixel_quality

FEATURES = [
    "b11_q95",
    "b12_q95",
    "topk_swir_difference",
    "background_swir_difference",
    "topk_background_excess",
    "hot_fraction",
    "swir_ratio_median",
    "ndvi_median",
    "blue_median",
    "b11_median",
    "b12_median",
    "b11_q90",
    "b12_q90",
    "normalized_swir_median",
    "normalized_swir_reverse",
    "normalized_swir_q95",
    "robust_background_z",
    "hot_pixel_count",
    "hot_area_m2",
    "largest_hot_component_m2",
    "hot_centroid_x",
    "hot_centroid_y",
]


def pixel_area_m2(scene):
    """Local projected cell area; the supplied geographic grid is not 20x20 m."""
    h, w = scene.cm.shape
    x, y = scene.transform * (w / 2, h / 2)
    xa, ya = scene.transform * (w / 2 + 1, h / 2)
    xb, yb = scene.transform * (w / 2, h / 2 + 1)
    xx, yy = transform(scene.crs, "EPSG:32631", [x, xa, xb], [y, ya, yb])
    return float(abs((xx[1] - xx[0]) * (yy[2] - yy[0]) - (xx[2] - xx[0]) * (yy[1] - yy[0])))


def upper_mean(values, k):
    values = np.asarray(values)
    k = min(k, len(values))
    return float(np.sort(values)[-k:].mean()) if k else np.nan


def extract(scenes, config):
    rows = []
    f = config["features"]
    for scene in scenes:
        qa = pixel_quality(scene, config["preprocess"])
        b = scene.bands
        diff = b["B12"] - b["B11"]
        hot = (b["B12"] > f["b12_threshold"]) & (diff > f["swir_difference_threshold"])
        area = pixel_area_m2(scene)
        for unit, roi in scene.masks.items():
            n = int(roi.sum())
            good = roi & qa["clear"]
            clear = int(good.sum())
            background = scene.backgrounds[unit]
            bg_good = background & qa["clear"] & ~qa["water"]
            bg_count = int(bg_good.sum())
            bg_fraction = bg_count / max(int(background.sum()), 1)
            usable = clear / n >= f["min_clear_fraction"]
            background_usable = (
                bg_count >= f["min_background_pixels"]
                and bg_fraction >= f["min_background_clear_fraction"]
            )
            flags = []
            if not (roi & qa["finite"]).any():
                flags.append("missing_all_spectral")
            elif not usable:
                flags.append("insufficient_clear_pixels")
            if (roi & qa["bright"]).any():
                flags.append("bright_cloud_test")
            if (roi & qa["outlier"]).any():
                flags.append("numeric_outlier")
            if (roi & qa["plateau"] & qa["clear"]).any():
                flags.append("upper_plateau_possible_saturation_unverified")
            if not background_usable:
                flags.append("background_unreliable")
            row = {
                "date": scene.date,
                "acquisition": scene.acquisition,
                "facility": unit,
                "roi_pixel_count": n,
                "clear_pixel_count": clear,
                "clear_fraction": clear / n,
                "usable": bool(usable),
                "nodata_fraction": float((roi & ~qa["finite"]).sum() / n),
                "background_pixel_count": bg_count,
                "background_clear_fraction": bg_fraction,
                "background_usable": bool(background_usable),
                "qa_flags": ";".join(flags) or "ok",
                "cloud_fraction": float((roi & qa["cloud"]).sum() / n),
                "bright_cloud_fraction": float((roi & qa["bright"]).sum() / n),
                "out_of_footprint_fraction": float((roi & ~qa["footprint"]).sum() / n),
                "upper_plateau_count": int((good & qa["plateau"]).sum()),
                "hot_detected": bool((good & hot).any()) if usable else None,
                "source": "supplied Sentinel-2 L2A; metadata/facilities.geojson",
                **{name: np.nan for name in FEATURES},
            }
            if usable:
                for band in ["b11", "b12"]:
                    row[band + "_median"] = float(np.median(b[band.upper()][good]))
                    row[band + "_q90"] = float(np.quantile(b[band.upper()][good], 0.9))
                denominator = b["B12"] + b["B11"]
                ratio_good = good & (denominator > 0.01)
                normalized = diff[ratio_good] / denominator[ratio_good]
                if len(normalized):
                    row["normalized_swir_median"] = float(np.median(normalized))
                    row["normalized_swir_reverse"] = -row["normalized_swir_median"]
                    row["normalized_swir_q95"] = float(np.quantile(normalized, 0.95))
                hot_mask = good & hot
                components, count = label(hot_mask)  # Four-neighbour connectivity.
                row["hot_pixel_count"] = int(hot_mask.sum())
                row["hot_area_m2"] = float(hot_mask.sum() * area)
                row["largest_hot_component_m2"] = (
                    float(np.bincount(components.ravel())[1:].max() * area) if count else 0.0
                )
                if hot_mask.any():
                    yy, xx = np.where(hot_mask)
                    row["hot_centroid_x"], row["hot_centroid_y"] = scene.transform * (
                        float(xx.mean()) + 0.5,
                        float(yy.mean()) + 0.5,
                    )
                row["b11_q95"] = float(np.quantile(b["B11"][good], 0.95))
                row["b12_q95"] = float(np.quantile(b["B12"][good], 0.95))
                row["topk_swir_difference"] = upper_mean(diff[good], f["top_k"])
                row["hot_fraction"] = float(hot[good].mean())
                row["swir_ratio_median"] = float(
                    np.median(b["B12"][good] / np.maximum(b["B11"][good], 0.01))
                )
                row["blue_median"] = float(np.median(b["B02"][good]))
                row["ndvi_median"] = float(
                    np.median(
                        (b["B8A"][good] - b["B04"][good])
                        / np.maximum(b["B8A"][good] + b["B04"][good], 0.01)
                    )
                )
                if background_usable:
                    row["background_swir_difference"] = float(np.median(diff[bg_good]))
                    row["topk_background_excess"] = (
                        row["topk_swir_difference"] - row["background_swir_difference"]
                    )
                    mad = float(
                        np.median(np.abs(diff[bg_good] - row["background_swir_difference"]))
                    )
                    row["robust_background_z"] = row["topk_background_excess"] / max(
                        1.4826 * mad, 0.005
                    )
            rows.append(row)
    frame = pd.DataFrame(rows)
    frame["hot_detected"] = frame.hot_detected.astype("boolean")
    return frame
