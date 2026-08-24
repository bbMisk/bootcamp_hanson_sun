import numpy as np
import pandas as pd
import pytest

from src.features import add_volatility_features


def sample_market_frame() -> pd.DataFrame:
    dates = pd.date_range("2026-01-05", periods=8, freq="B")
    return pd.DataFrame(
        {
            "date": dates,
            "high": [101, 102, 103, 104, 105, 106, 107, 108],
            "low": [99, 100, 101, 102, 103, 104, 105, 106],
            "close": [100, 101, 102, 103, 104, 105, 106, 107],
            "volume": [100, 110, 120, 130, 140, 150, 160, 170],
            "log_return": [0.01, 0.02, 0.03, 0.04, 0.05, 0.06, 0.07, 0.08],
        }
    )


def test_add_volatility_features_creates_leakage_safe_predictors_and_weekday_encoding():
    source = sample_market_frame()

    result = add_volatility_features(source, horizon=2, trading_days=252)

    assert result.loc[2, "return_lag_1"] == pytest.approx(0.02)
    expected_trailing = np.sqrt(252 / 2 * (0.02**2 + 0.03**2))
    assert result.loc[2, "trailing_vol_2d"] == pytest.approx(expected_trailing)
    assert result.loc[0, "intraday_range"] == pytest.approx(0.02)
    assert result.loc[2, "volume_change_2d"] == pytest.approx(0.20)
    assert result.loc[0, "weekday_Monday"] == 1
    assert result.loc[0, "weekday_Tuesday"] == 0
    assert set(
        [
            "weekday_Monday",
            "weekday_Tuesday",
            "weekday_Wednesday",
            "weekday_Thursday",
            "weekday_Friday",
        ]
    ).issubset(result.columns)


def test_add_volatility_features_target_uses_only_the_next_declared_horizon():
    result = add_volatility_features(sample_market_frame(), horizon=2, trading_days=252)

    expected_first = np.sqrt(252 / 2 * (0.02**2 + 0.03**2))
    expected_second = np.sqrt(252 / 2 * (0.03**2 + 0.04**2))
    assert result.loc[0, "target_vol_2d"] == pytest.approx(expected_first)
    assert result.loc[1, "target_vol_2d"] == pytest.approx(expected_second)
    assert result["target_vol_2d"].tail(2).isna().all()


def test_add_volatility_features_does_not_let_future_changes_rewrite_past_predictors():
    source = sample_market_frame()
    baseline = add_volatility_features(source, horizon=2)
    changed = source.copy()
    changed.loc[4:, ["high", "low", "close", "volume", "log_return"]] *= 10
    mutated = add_volatility_features(changed, horizon=2)

    predictor_columns = [
        "return_lag_1",
        "trailing_vol_2d",
        "intraday_range",
        "volume_change_2d",
        "weekday_Monday",
    ]
    pd.testing.assert_frame_equal(
        baseline.loc[:3, predictor_columns], mutated.loc[:3, predictor_columns]
    )


def test_add_volatility_features_preserves_input_and_rejects_bad_time_order():
    source = sample_market_frame()
    snapshot = source.copy(deep=True)

    add_volatility_features(source)

    pd.testing.assert_frame_equal(source, snapshot)
    reversed_frame = source.iloc[::-1].reset_index(drop=True)
    with pytest.raises(ValueError, match="strictly increasing"):
        add_volatility_features(reversed_frame)
