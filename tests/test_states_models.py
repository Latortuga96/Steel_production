import numpy as np
import pandas as pd
import pytest
import yaml

from qairbon_steel.common import load_config
from qairbon_steel.models import compare_models, daily_evidence, mass_balance
from qairbon_steel.production import engineering_months
from qairbon_steel.states import infer_states, smooth_two_state


def test_hmm_separates_synthetic_evidence_without_dates_as_labels():
    dates = pd.date_range("2023-07-01", periods=40, freq="2D")
    result = smooth_two_state(np.r_[np.zeros(20), np.full(20, 3.0)], dates)
    assert result[:10].mean() < 0.1 and result[-10:].mean() > 0.9
    assert np.all((0 <= result) & (result <= 1))


def test_hmm_does_not_force_monotonic_shutdown():
    result = smooth_two_state(
        np.r_[np.zeros(12), np.full(12, 4), np.zeros(12)], pd.date_range("2023-07-01", periods=36)
    )
    assert result[15:20].mean() > 0.9 and result[-5:].mean() < 0.1


def test_hmm_long_gap_reduces_temporal_coupling():
    tight = smooth_two_state([6, 0], ["2023-07-01", "2023-07-02"])
    loose = smooth_two_state([6, 0], ["2023-07-01", "2023-12-01"])
    assert loose[1] < tight[1]


def test_missing_states_stay_unknown():
    data = pd.DataFrame(
        {
            "acquisition": ["x", "y"],
            "date": ["2023-07-01", "2023-07-02"],
            "facility": ["bf1", "bf1"],
            "usable": [True, False],
            "robust_background_z": [4, np.nan],
            "hot_pixel_count": [3, np.nan],
        }
    )
    result = infer_states(data, {"dwell_days": 14, "dwell_sensitivity_days": [3, 14, 30]})
    assert result.optical_state.tolist() == ["high_anomaly", "unknown"]
    assert np.isnan(result.high_anomaly_probability.iloc[1])


def test_unknown_calendar_days_are_not_imputed_as_off():
    config = load_config("config.example.yaml")
    states = pd.DataFrame(
        {
            "date": ["2023-07-01", "2023-07-01"],
            "facility": ["bf1", "bf2"],
            "high_anomaly_probability": [1, 1],
        }
    )
    result = daily_evidence(states, config)
    assert result.loc[result.date.dt.month == 12, "bf1_probability"].isna().all()
    assert not result.loc[result.date.dt.month == 12, "bf1_supported"].any()


def test_zero_hot_metal_is_zero_steel_not_scrap_only_operation():
    np.testing.assert_array_equal(mass_balance([0, 0], 0.25, 0.94, 100), [0, 0])


def test_scrap_mass_fraction_has_correct_units_and_bottleneck():
    assert mass_balance(85, 0.15, 0.94, 1000) == pytest.approx(94)
    assert mass_balance(85, 0.15, 0.94, 80) == pytest.approx(80)
    with pytest.raises(ValueError):
        mass_balance(-1, 0.15, 0.94, 80)


def test_leap_year_annual_capacity_and_asymmetric_one_furnace():
    config = load_config("config.example.yaml")
    p = {
        k: v["base"]
        for k, v in yaml.safe_load(config["assumptions"].read_text())["parameters"].items()
    }
    p.update(
        bf1_utilization_before=0,
        bf1_utilization_after=0,
        bf2_utilization=1,
        bf2_hot_metal_capacity_tpy=1800000,
        steelshop_crude_capacity_tpy=10000000,
    )
    result = engineering_months(p, None, "2024-01-01", "2025-01-01")
    assert result.calendar_days.sum() == 366
    assert result.bf1_hot_metal_tonnes_scenario.sum() == 0
    assert result.bf2_hot_metal_tonnes_scenario.sum() == pytest.approx(1800000)
    expected = 1800000 / (1 - p["scrap_fraction_of_metallic_charge"]) * p["metallic_to_crude_yield"]
    assert result.crude_steel_tonnes.sum() == pytest.approx(expected)


def test_model_comparison_all_months_and_annual_nonleakage(tmp_path):
    config = load_config("config.example.yaml")
    config["output_dir"] = tmp_path
    dates = pd.date_range("2023-07-01", periods=62, freq="3D")
    dates = dates[dates < pd.Timestamp("2024-01-01")]
    states = pd.DataFrame(
        [
            {"date": d.isoformat(), "facility": u, "high_anomaly_probability": 0.8}
            for d in dates
            for u in ["bf1", "bf2"]
        ]
    )
    obs = states.assign(usable=True, topk_background_excess=0.1)
    months = pd.date_range("2023-07-01", periods=6, freq="MS").strftime("%Y-%m")
    pd.DataFrame(
        {
            "month": months,
            "estimate_tonnes": 150000,
            "low_tonnes": 80000,
            "high_tonnes": [4600000 / 365 * pd.Timestamp(m).days_in_month for m in months],
        }
    ).to_csv(tmp_path / "monthly_production.csv", index=False)
    assumptions = yaml.safe_load(config["assumptions"].read_text())
    first = compare_models(states, obs, assumptions, config)
    assumptions["annual_plausibility"]["crude_steel_2023_tonnes"] = 1
    second = compare_models(states, obs, assumptions, config)
    pd.testing.assert_frame_equal(first, second)
    assert len(first) == 6 and first.month.tolist() == months.tolist()
    assert (first.estimated_steel_tonnes_low <= first.estimated_steel_tonnes_central).all()
    assert (first.estimated_steel_tonnes_central <= first.estimated_steel_tonnes_high).all()
    assert (
        first.estimated_utilization_high <= 1.15 + 1e-10
    ).all()  # Explicit upper capacity stress vs 4 Mt reference.
    assert set(pd.read_csv(tmp_path / "model_comparison.csv").model) == {"M0", "M1", "M1_split"}
