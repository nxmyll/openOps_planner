
import pandas as pd
import pytest

from openops.planner import (
    calculate_plan,
    validate_split
)


def test_85_15_split_matches():
    result = validate_split(850, 150, 0.85)

    assert result["matches"]
    assert result["actual_utr_share"] == pytest.approx(85.0)


def test_split_detects_mismatch():
    result = validate_split(800, 200, 0.85)

    assert not result["matches"]
    assert result["utr_variance_pp"] == pytest.approx(-5.0)


def test_required_headcount_uses_buffered_w1():
    df = pd.DataFrame({
        "forecast_volume": [1000],
        "w1_volume": [1000],
        "available_hc": [2]
    })

    result = calculate_plan(
        df,
        efficiency=100,
        productive_hours=5,
        buffer=0.05
    )

    assert result.loc[0, "required_hc"] == pytest.approx(2.1)


def test_rejects_zero_efficiency():
    df = pd.DataFrame({
        "forecast_volume": [1000],
        "w1_volume": [1000],
        "available_hc": [2]
    })

    with pytest.raises(ValueError):
        calculate_plan(df, efficiency=0)
