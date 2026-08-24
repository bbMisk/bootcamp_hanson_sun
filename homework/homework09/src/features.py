"""Leakage-aware features for the SPY five-day volatility monitor."""

from __future__ import annotations

import numpy as np
import pandas as pd


def add_volatility_features(
    frame: pd.DataFrame,
    *,
    horizon: int = 5,
    trading_days: int = 252,
) -> pd.DataFrame:
    """Return a copy with trailing predictors and a forward realized-volatility target."""
    if not isinstance(horizon, int) or horizon <= 0:
        raise ValueError("horizon must be a positive integer")
    if not isinstance(trading_days, int) or trading_days <= 0:
        raise ValueError("trading_days must be a positive integer")

    required = ["date", "high", "low", "close", "volume", "log_return"]
    missing = [column for column in required if column not in frame.columns]
    if missing:
        raise KeyError(f"missing columns: {missing}")

    result = frame.copy(deep=True)
    result["date"] = pd.to_datetime(result["date"], errors="coerce")
    if result["date"].isna().any():
        raise ValueError("date contains invalid values")
    if not result["date"].is_monotonic_increasing or not result["date"].is_unique:
        raise ValueError("date must be strictly increasing and unique")

    numeric_columns = ["high", "low", "close", "volume", "log_return"]
    for column in numeric_columns:
        result[column] = pd.to_numeric(result[column], errors="coerce")
    if result[numeric_columns].isna().any().any():
        raise ValueError("feature inputs must be numeric and nonmissing")
    if not np.isfinite(result[numeric_columns].to_numpy(dtype=float)).all():
        raise ValueError("feature inputs must be finite")
    if (result[["high", "low", "close"]] <= 0).any().any():
        raise ValueError("prices must be positive")
    if (result["high"] < result["low"]).any():
        raise ValueError("high must be greater than or equal to low")
    if (result["volume"] < 0).any():
        raise ValueError("volume must be nonnegative")

    trailing_name = f"trailing_vol_{horizon}d"
    volume_name = f"volume_change_{horizon}d"
    target_name = f"target_vol_{horizon}d"

    result["return_lag_1"] = result["log_return"].shift(1)
    squared_return = result["log_return"].pow(2)
    result[trailing_name] = np.sqrt(
        trading_days / horizon * squared_return.rolling(horizon).sum()
    )
    result["intraday_range"] = (result["high"] - result["low"]) / result["close"]
    result[volume_name] = result["volume"].pct_change(
        periods=horizon, fill_method=None
    )
    result[volume_name] = result[volume_name].replace([np.inf, -np.inf], np.nan)

    weekdays = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
    weekday = pd.Categorical(
        result["date"].dt.day_name(), categories=weekdays, ordered=False
    )
    encoded = pd.get_dummies(weekday, prefix="weekday", dtype=int)
    encoded.index = result.index
    result = pd.concat([result, encoded], axis=1)

    future_sum = squared_return.rolling(horizon).sum().shift(-horizon)
    result[target_name] = np.sqrt(trading_days / horizon * future_sum)
    return result
