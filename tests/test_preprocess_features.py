from pathlib import Path

import numpy as np
import pytest
import rasterio
from rasterio.transform import from_origin

from qairbon_steel.common import load_config
from qairbon_steel.features import extract, pixel_area_m2
from qairbon_steel.preprocess import Scene, align, pixel_quality, scale_reflectance


def test_normalized_swir_orientation_and_zero_denominator(scene, config):
    scene.bands["B11"][3:6, 3:6] = 0.1
    scene.bands["B12"][3:6, 3:6] = 0.3
    row = extract([scene], config).iloc[0]
    assert row.normalized_swir_median == pytest.approx(0.5)
    assert row.normalized_swir_reverse == pytest.approx(-0.5)
    scene.bands["B11"][3:6, 3:6] = 0
    scene.bands["B12"][3:6, 3:6] = 0
    row = extract([scene], config).iloc[0]
    assert np.isnan(row.normalized_swir_median)


def test_hot_area_uses_projected_grid_area_not_assumed_native_resolution(scene, config):
    scene.crs = "EPSG:32631"
    scene.transform = from_origin(650000, 4810000, 30, 30)
    assert pixel_area_m2(scene) == pytest.approx(900)
    scene.bands["B12"][3:5, 3:5] = 0.5
    row = extract([scene], config).iloc[0]
    assert row.hot_area_m2 == pytest.approx(3600)
    assert row.largest_hot_component_m2 == pytest.approx(3600)


@pytest.fixture
def config():
    c = load_config(Path(__file__).parents[1] / "config.example.yaml")
    c["preprocess"]["cloud_buffer_pixels"] = 0
    c["preprocess"]["footprint_edge_pixels"] = 0
    c["features"]["min_background_pixels"] = 3
    return c


@pytest.fixture
def scene():
    shape = (9, 9)
    roi = np.zeros(shape, bool)
    roi[3:6, 3:6] = True
    bg = ~roi
    bands = {b: np.full(shape, 0.15) for b in ["B02", "B03", "B04", "B8A", "B11", "B12"]}
    return Scene(
        "20230701T100000",
        "2023-07-01T10:00:00",
        bands,
        np.zeros(shape),
        from_origin(4.8, 43.5, 0.0002, 0.0002),
        "EPSG:4326",
        None,
        {"bf1": roi},
        {"bf1": bg},
    )


def test_float_reflectance_not_double_scaled():
    a = np.array([0.05, 0.3, 1.5], dtype=np.float32)
    actual, _ = scale_reflectance(a)
    np.testing.assert_allclose(actual, a)


def test_integer_scaling_requires_explicit_metadata():
    with pytest.raises(ValueError, match="explicit scale"):
        scale_reflectance(np.array([1000, 3000], dtype=np.uint16))


def test_explicit_raw_dn_offset_and_nodata():
    a = np.array([0, 1500, 4000], dtype=np.uint16)
    actual, _ = scale_reflectance(a, 0.0001, -0.1, nodata=0)
    assert np.isnan(actual[0])
    np.testing.assert_allclose(actual[1:], [0.05, 0.3])


def test_zero_cloud_mask_nodata_must_remain_clear(tmp_path, config):
    path = tmp_path / "CM.tif"
    profile = {
        "driver": "GTiff",
        "width": 4,
        "height": 4,
        "count": 1,
        "dtype": "uint8",
        "crs": "EPSG:4326",
        "transform": from_origin(4.8, 43.5, 0.0002, 0.0002),
        "nodata": 0,
    }
    with rasterio.open(path, "w", **profile) as dst:
        dst.write(np.zeros((4, 4), np.uint8), 1)
    with rasterio.open(path) as reference:
        actual = align(path, reference, config["preprocess"], categorical=True)
    assert np.isfinite(actual).all() and (actual == 0).all()


def test_cloud_mask_resampling_never_creates_fractional_classes(tmp_path, config):
    mask = tmp_path / "mask.tif"
    ref = tmp_path / "ref.tif"
    for path, n, res, data in [
        (mask, 2, 0.0004, np.array([[0, 1], [1, 0]], np.uint8)),
        (ref, 4, 0.0002, np.zeros((4, 4), np.uint8)),
    ]:
        with rasterio.open(
            path,
            "w",
            driver="GTiff",
            width=n,
            height=n,
            count=1,
            dtype="uint8",
            crs="EPSG:4326",
            transform=from_origin(4.8, 43.5, res, res),
        ) as dst:
            dst.write(data, 1)
    with rasterio.open(ref) as reference:
        actual = align(mask, reference, config["preprocess"], categorical=True)
    assert set(np.unique(actual)) == {0.0, 1.0}


def test_unknown_observation_is_not_off(scene, config):
    scene.bands["B12"][:] = np.nan
    row = extract([scene], config).iloc[0]
    assert not row.usable and np.isnan(row.topk_background_excess)
    assert row.hot_detected is __import__("pandas").NA


def test_cloud_dilation_rejects_adjacent_hot_pixels(scene, config):
    scene.cm[4, 2] = 1
    scene.bands["B12"][4, 3] = 1.0
    config["preprocess"]["cloud_buffer_pixels"] = 1
    config["features"]["min_clear_fraction"] = 0.5
    row = extract([scene], config).iloc[0]
    assert row.usable and not row.hot_detected


def test_unflagged_bright_cloud_rejected(scene, config):
    scene.bands["B02"][3:6, 3:6] = 0.7
    scene.bands["B8A"][3:6, 3:6] = 0.7
    assert not extract([scene], config).iloc[0].usable


def test_hot_thresholds_must_be_collocated(scene, config):
    scene.bands["B12"][3, 3] = 0.5
    scene.bands["B11"][3, 3] = 0.45
    scene.bands["B12"][4, 4] = 0.25
    scene.bands["B11"][4, 4] = 0.05
    assert not extract([scene], config).iloc[0].hot_detected


def test_local_background_removes_common_offset(scene, config):
    scene.bands["B12"][3:6, 3:6] += 0.30
    first = extract([scene], config).iloc[0]
    scene.bands["B12"] += 0.1
    second = extract([scene], config).iloc[0]
    assert second.topk_swir_difference > first.topk_swir_difference
    assert second.topk_background_excess == pytest.approx(first.topk_background_excess)


def test_bad_background_keeps_raw_features_but_not_adjusted(scene, config):
    scene.cm[scene.backgrounds["bf1"]] = 1
    row = extract([scene], config).iloc[0]
    assert row.usable and not row.background_usable
    assert np.isfinite(row.b12_q95) and np.isnan(row.topk_background_excess)


def test_numeric_outlier_and_plateau_sensitivity(scene, config):
    scene.bands["B12"][3, 3] = 6.0
    scene.bands["B12"][3, 4] = 1.51
    qa = pixel_quality(scene, config["preprocess"])
    assert not qa["clear"][3, 3] and qa["clear"][3, 4]
    config["preprocess"]["exclude_upper_plateau"] = True
    assert not pixel_quality(scene, config["preprocess"])["clear"][3, 4]


def test_footprint_edges_not_valid_through_nodata(scene, config):
    scene.bands["B12"][:, 0] = np.nan
    config["preprocess"]["footprint_edge_pixels"] = 1
    qa = pixel_quality(scene, config["preprocess"])
    assert not qa["clear"][:, 1].any()
