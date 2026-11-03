from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

from qairbon_steel.common import load_config
from qairbon_steel.inventory import discover
from qairbon_steel.production import build_production, engineering_months
from qairbon_steel.temporal import detect_change, gap_statistics, monthly_activity


@pytest.fixture
def config():
    c = load_config(Path(__file__).parents[1] / "config.example.yaml")
    c["temporal"]["permutation_count"] = 19
    return c


@pytest.fixture
def parameters(config):
    a = yaml.safe_load(config["assumptions"].read_text())
    return {k: v["base"] for k, v in a["parameters"].items()}


def test_missing_data_is_explicit_blocker(tmp_path, config):
    config["data_dir"] = tmp_path / "missing"
    with pytest.raises(FileNotFoundError, match="No real observations"):
        discover(config)


def test_datetime_units_gaps_in_days():
    s = gap_statistics(["2023-07-01T10:00:00", "2023-07-03T10:00:00", "2023-07-06T10:00:00"])
    assert s["median_gap_days"] == 2.5 and s["max_gap_days"] == 3


def test_no_gap_estimate_from_single_view():
    assert np.isnan(gap_statistics(["2023-07-01"])["median_gap_days"])


def test_two_sided_change_finds_increase_without_event_label(config):
    dates = pd.date_range("2023-07-01", periods=50, freq="3D")
    d = pd.DataFrame({"date": dates, "usable": True, "proxy": [0.0] * 25 + [1.0] * 25})
    result, _ = detect_change(d, "proxy", config["temporal"], permutations=False)
    assert result["direction"] == "increase" and result["bic_improvement"] > 0
    assert dates[24] <= pd.Timestamp(result["change_date"]) <= dates[25]


def test_constant_series_does_not_invent_change(config):
    d = pd.DataFrame(
        {"date": pd.date_range("2023-07-01", periods=30), "usable": True, "proxy": 0.1}
    )
    fit, _ = detect_change(d, "proxy", config["temporal"])
    assert fit["change_date"] is None


def test_rejected_extreme_cannot_move_split(config):
    d = pd.DataFrame(
        {
            "date": pd.date_range("2023-07-01", periods=40, freq="3D"),
            "usable": True,
            "proxy": [1.0] * 20 + [0.0] * 20,
        }
    )
    first, _ = detect_change(d, "proxy", config["temporal"])
    extra = pd.DataFrame({"date": [pd.Timestamp("2023-12-01")], "usable": [False], "proxy": [1e9]})
    second, _ = detect_change(pd.concat([d, extra]), "proxy", config["temporal"])
    assert first == second


def test_permutation_is_reproducible(config):
    d = pd.DataFrame(
        {
            "date": pd.date_range("2023-07-01", periods=40, freq="3D"),
            "usable": True,
            "proxy": np.sin(np.arange(40)),
        }
    )
    a, _ = detect_change(d, "proxy", config["temporal"])
    b, _ = detect_change(d, "proxy", config["temporal"])
    assert a == b


def test_six_months_preserved_without_interpolation(config):
    d = pd.DataFrame(
        {
            "date": ["2023-07-01T10:00:00"],
            "facility": ["bf1"],
            "usable": [False],
            "clear_pixel_count": [0],
            "roi_pixel_count": [10],
            "hot_detected": pd.array([None], dtype="boolean"),
        }
    )
    for name in [
        "b12_q95",
        "b11_q95",
        "topk_swir_difference",
        "background_swir_difference",
        "topk_background_excess",
        "hot_fraction",
    ]:
        d[name] = np.nan
    result = monthly_activity(d, config)
    assert len(result) == 6 and result.usable_count.sum() == 0
    assert result.topk_background_excess_median.isna().all()
    assert set(result.status) == {"missing_no_interpolation"}


def test_integrated_chain_mass_balance(parameters):
    d = engineering_months(parameters, "2023-09-05")
    assert d.calendar_days.sum() == 184
    assert d.bf1_higher_regime_days_assumed.sum() == 66
    expected = (
        d.bf1_hot_metal_tonnes_scenario
        + d.bf2_hot_metal_tonnes_scenario
        + d.scrap_charge_tonnes_scenario
    ) * parameters["metallic_to_crude_yield"]
    np.testing.assert_allclose(d.steel_from_charge_tonnes, expected)
    assert (d.crude_steel_tonnes <= d.steelshop_ceiling_tonnes).all()
    assert not np.allclose(
        d.crude_steel_tonnes, d.bf1_hot_metal_tonnes_scenario + d.bf2_hot_metal_tonnes_scenario
    )


def test_steelshop_bottleneck_caps_output(parameters):
    parameters["steelshop_crude_capacity_tpy"] = 100000
    d = engineering_months(parameters, None)
    assert d.steelshop_ceiling_binding.all()
    np.testing.assert_allclose(d.crude_steel_tonnes, d.steelshop_ceiling_tonnes)


def test_invalid_physics_rejected(parameters):
    parameters["scrap_fraction_of_metallic_charge"] = 1.0
    with pytest.raises(ValueError, match="Scrap"):
        engineering_months(parameters, None)


def test_ceiling_before_split_cannot_be_offset_by_later_spare_capacity(parameters):
    parameters["steelshop_availability"] = 0.75
    september = engineering_months(parameters, "2023-09-05").query("month == '2023-09'").iloc[0]
    assert september.crude_steel_tonnes == pytest.approx(155765.99516518935)
    assert september.steelshop_ceiling_binding
    assert september.crude_steel_tonnes < min(
        september.steel_from_charge_tonnes, september.steelshop_ceiling_tonnes
    )


def test_less_hot_metal_does_not_force_half_site_output(parameters):
    d = engineering_months(parameters, "2023-10-01")
    # Both September and November have 30 days, but residual BF1 and scrap matter.
    sept = d[d.month == "2023-09"].crude_steel_tonnes.iloc[0]
    nov = d[d.month == "2023-11"].crude_steel_tonnes.iloc[0]
    assert nov / sept != pytest.approx(0.5, abs=1e-4)


def test_annual_context_does_not_calibrate_scenarios(config):
    assumptions = yaml.safe_load(config["assumptions"].read_text())
    changes = {
        "bf1": {
            "change_date": "2023-09-05",
            "direction": "decrease",
            "support_start": "2023-08-12",
            "support_end": "2023-09-14",
        }
    }
    sensitivity = pd.DataFrame(columns=["facility", "direction", "change_date"])
    obs = pd.DataFrame({"date": ["2023-07-01"], "facility": ["bf1"], "usable": [True]})
    months = pd.date_range("2023-07-01", periods=6, freq="MS").strftime("%Y-%m")
    activity = pd.DataFrame(
        {"month": months, "facility": "bf1", "clear_pixel_coverage_fraction": 0.8}
    )
    first = build_production(assumptions, changes, sensitivity, activity, config, obs)[0]
    assumptions["annual_plausibility"]["crude_steel_2023_tonnes"] = 12345678
    second = build_production(assumptions, changes, sensitivity, activity, config, obs)[0]
    pd.testing.assert_frame_equal(first, second)


def test_scenario_inputs_have_sources_or_explicit_assumption(config):
    a = yaml.safe_load(config["assumptions"].read_text())
    refs = set(pd.read_csv(config["references"]).id) | {"ASSUMED"}
    for spec in a["parameters"].values():
        assert spec["low"] <= spec["base"] <= spec["high"]
        assert set(spec["source_ids"]) <= refs
        assert spec["status"] and spec["note"]
