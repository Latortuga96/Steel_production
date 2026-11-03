"""Cross-check presentation accounting against the authoritative scenario model."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

from qairbon_steel.production import engineering_months
from qairbon_steel.scenario_analysis import daily_contributions, one_at_a_time

ROOT = Path(__file__).parents[1]


@pytest.fixture
def assumptions():
    return yaml.safe_load((ROOT / "metadata/assumptions.yaml").read_text())


@pytest.mark.parametrize("availability", [0.90, 0.75])
def test_daily_furnace_attribution_matches_model_with_and_without_binding_ceiling(
    assumptions, availability
):
    p = {name: spec["base"] for name, spec in assumptions["parameters"].items()}
    p["steelshop_availability"] = availability
    daily = daily_contributions(p, "2023-09-05")
    monthly = daily.groupby("month").total_crude_steel_tonnes.sum()
    expected = engineering_months(p, "2023-09-05").crude_steel_tonnes
    np.testing.assert_allclose(monthly, expected, rtol=1e-12)
    assert len(daily) == 184
    assert (daily.total_crude_steel_tonnes <= daily.daily_site_ceiling_tonnes + 1e-7).all()
    if availability == 0.75:
        assert daily.ceiling_allocation_factor.min() < 1
        september = daily[daily.month == "2023-09"]
        assert september.total_crude_steel_tonnes.sum() == pytest.approx(155765.99516518935)


def test_zero_hot_metal_creates_neither_steel_nor_spurious_furnace_contributions(assumptions):
    p = {name: spec["base"] for name, spec in assumptions["parameters"].items()}
    p.update(bf1_utilization_before=0, bf1_utilization_after=0, bf2_utilization=0)
    daily = daily_contributions(p, "2023-09-05")
    assert daily.total_crude_steel_tonnes.sum() == 0
    assert daily.bf1_crude_steel_equivalent_tonnes.sum() == 0
    assert daily.bf2_crude_steel_equivalent_tonnes.sum() == 0


def test_tornado_is_one_input_at_a_time_and_date_uses_fixed_industrial_parameters(assumptions):
    base = {name: spec["base"] for name, spec in assumptions["parameters"].items()}
    rows = one_at_a_time(assumptions, "2023-09-05", ("2023-08-12", "2023-09-14"))
    assert len(rows) == len(base) + 1
    for row in rows.itertuples():
        for setting in ["low", "high"]:
            p = dict(base)
            split = "2023-09-05"
            if row.parameter == "candidate_split_date":
                split = getattr(row, f"{setting}_input")
            else:
                p[row.parameter] = getattr(row, f"{setting}_input")
            expected = engineering_months(p, split).crude_steel_tonnes.sum()
            assert getattr(row, f"output_at_{setting}_tonnes") == pytest.approx(expected)
    assert pd.Series(rows.central_output_tonnes).nunique() == 1
