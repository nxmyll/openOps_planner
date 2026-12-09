
from __future__ import annotations

import pandas as pd

REQUIRED_COLUMNS = {
    "forecast_volume",
    "w1_volume",
    "available_hc"
}


def sample_data() -> pd.DataFrame:
    """Return fictional example warehouse data."""

    return pd.DataFrame({
        "date": [
            "2026-12-09",
            "2026-12-10",
            "2026-12-11",
            "2026-12-12"
        ],
        "forecast_volume": [92000, 101000, 98000, 105000],
        "w1_volume": [88000, 97000, 94000, 99000],
        "available_hc": [125, 132, 128, 135],
        "utr_volume": [78200, 85850, 83300, 89250],
        "otr_volume": [13800, 15150, 14700, 15750],
        "absences": [4, 3, 5, 2]
    })


def validate_split(
    utr_volume: float,
    otr_volume: float,
    target_utr_share: float = 0.85,
    tolerance_pp: float = 1.0
) -> dict:

    total = float(utr_volume) + float(otr_volume)

    if total <= 0:
        raise ValueError("Total volume must be greater than zero.")

    if not 0 <= target_utr_share <= 1:
        raise ValueError("Target split must be between 0 and 1.")

    actual_utr = float(utr_volume) / total
    actual_otr = float(otr_volume) / total

    variance_pp = (
        actual_utr - target_utr_share
    ) * 100

    return {
        "actual_utr_share": actual_utr * 100,
        "actual_otr_share": actual_otr * 100,
        "target_utr_share": target_utr_share * 100,
        "target_otr_share": (1 - target_utr_share) * 100,
        "utr_variance_pp": variance_pp,
        "tolerance": tolerance_pp,
        "matches": abs(variance_pp) <= tolerance_pp
    }


def calculate_plan(
    data: pd.DataFrame,
    utr_share: float = 0.85,
    efficiency: float = 100.0,
    productive_hours: float = 7.5,
    buffer: float = 0.05
) -> pd.DataFrame:

    missing = REQUIRED_COLUMNS - set(data.columns)

    if missing:
        raise ValueError(
            f"Missing required columns: {', '.join(sorted(missing))}"
        )

    if not 0 <= utr_share <= 1:
        raise ValueError("UTR share must be between 0 and 1.")

    if efficiency <= 0 or productive_hours <= 0:
        raise ValueError("Efficiency and hours must be positive.")

    if buffer < 0:
        raise ValueError("Buffer cannot be negative.")

    out = data.copy()

    for col in REQUIRED_COLUMNS:
        out[col] = pd.to_numeric(out[col], errors="raise")

    if (out[list(REQUIRED_COLUMNS)] < 0).any().any():
        raise ValueError("Values cannot be negative.")

    out["w1_plus_buffer"] = (
        out["w1_volume"] * (1 + buffer)
    )

    out["forecast_utr"] = (
        out["forecast_volume"] * utr_share
    )

    out["forecast_otr"] = (
        out["forecast_volume"] * (1 - utr_share)
    )

    out["w1_buffer_utr"] = (
        out["w1_plus_buffer"] * utr_share
    )

    out["w1_buffer_otr"] = (
        out["w1_plus_buffer"] * (1 - utr_share)
    )

    out["required_hc"] = (
        out["w1_plus_buffer"] /
        (efficiency * productive_hours)
    )

    out["hc_gap"] = (
        out["available_hc"] - out["required_hc"]
    )

    out["capacity_volume"] = (
        out["available_hc"] *
        efficiency *
        productive_hours
    )

    out["capacity_vs_w1_buffer"] = (
        out["capacity_volume"] -
        out["w1_plus_buffer"]
    )

    return out
