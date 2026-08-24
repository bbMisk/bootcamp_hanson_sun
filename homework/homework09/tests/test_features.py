import numpy as np
import pandas as pd
import pytest

from src.features import add_volatility_features


def sample_frame() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "date": pd.date_range("2026-01-05", periods=6, freq="B"),
            "high": [101, 102, 103, 104, 105, 106],
            "low": [99, 100, 101, 102, 103, 104],
            "close": [100, 101, 102, 103, 104, 105],
            "volume": [100, 110, 120, 130, 140, 150],
            "log_return": [0.01, 0.02, 0.03, 0.04, 0.05, 0.06],
        }
    )


def test_add_volatility_features_builds_numeric_and_categorical_features_with_target():
    result = add_volatility_features(sample_frame(), horizon=2, trading_days=252)

    assert result.loc[2, "return_lag_1"] == pytest.approx(0.02)
    assert result.loc[2, "trailing_vol_2d"] == pytest.approx(
        np.sqrt(252 / 2 * (0.02**2 + 0.03**2))
    )
    assert result.loc[0, "intraday_range"] == pytest.approx(0.02)
    assert result.loc[0, "weekday_Monday"] == 1
    assert result.loc[0, "target_vol_2d"] == pytest.approx(
        np.sqrt(252 / 2 * (0.02**2 + 0.03**2))
    )


def test_add_volatility_features_preserves_source_and_rejects_out_of_order_dates():
    source = sample_frame()
    snapshot = source.copy(deep=True)

    add_volatility_features(source)

    pd.testing.assert_frame_equal(source, snapshot)
    with pytest.raises(ValueError, match="strictly increasing"):
        add_volatility_features(source.iloc[::-1].reset_index(drop=True))
