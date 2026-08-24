"""Reusable exploratory-data-analysis summaries.

The helper returns display-ready tables instead of printing so notebooks and tests can
reuse the same evidence.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def eda_summary(
    frame: pd.DataFrame,
    *,
    missing_threshold: float = 0.20,
    near_zero_variance: float = 1e-12,
    dominant_category: float = 0.95,
) -> dict[str, object]:
    """Profile numeric, categorical, and datetime columns without mutating *frame*."""
    if not 0 <= missing_threshold <= 1:
        raise ValueError("missing threshold must be between 0 and 1")
    if near_zero_variance < 0:
        raise ValueError("near-zero-variance threshold must be nonnegative")
    if not 0 <= dominant_category <= 1:
        raise ValueError("dominant-category threshold must be between 0 and 1")

    data = frame.copy(deep=True)
    missing_count = data.isna().sum()
    missing_fraction = data.isna().mean()

    numeric_columns = data.select_dtypes(include="number").columns.tolist()
    datetime_columns = data.select_dtypes(
        include=["datetime", "datetimetz"]
    ).columns.tolist()
    categorical_columns = [
        column
        for column in data.columns
        if column not in numeric_columns and column not in datetime_columns
    ]

    numeric_rows: list[dict[str, object]] = []
    for column in numeric_columns:
        values = pd.to_numeric(data[column], errors="coerce")
        numeric_rows.append(
            {
                "column": column,
                "count": int(values.count()),
                "missing_count": int(missing_count[column]),
                "missing_fraction": float(missing_fraction[column]),
                "unique": int(values.nunique(dropna=True)),
                "mean": float(values.mean()) if values.count() else np.nan,
                "median": float(values.median()) if values.count() else np.nan,
                "std": float(values.std(ddof=1)) if values.count() > 1 else np.nan,
                "min": float(values.min()) if values.count() else np.nan,
                "max": float(values.max()) if values.count() else np.nan,
                "skew": float(values.skew()) if values.count() > 2 else np.nan,
                "kurtosis": float(values.kurt()) if values.count() > 3 else np.nan,
            }
        )
    numeric = pd.DataFrame(
        numeric_rows,
        columns=[
            "column",
            "count",
            "missing_count",
            "missing_fraction",
            "unique",
            "mean",
            "median",
            "std",
            "min",
            "max",
            "skew",
            "kurtosis",
        ],
    ).set_index("column")

    categorical_rows: list[dict[str, object]] = []
    for column in categorical_columns:
        counts = data[column].value_counts(dropna=False)
        for value, count in counts.items():
            categorical_rows.append(
                {
                    "column": column,
                    "value": "<MISSING>" if pd.isna(value) else value,
                    "count": int(count),
                    "proportion": float(count / len(data)) if len(data) else np.nan,
                }
            )
    categorical = pd.DataFrame(
        categorical_rows, columns=["column", "value", "count", "proportion"]
    )

    datetime_rows: list[dict[str, object]] = []
    for column in datetime_columns:
        values = pd.to_datetime(data[column], errors="coerce")
        datetime_rows.append(
            {
                "column": column,
                "count": int(values.count()),
                "missing_count": int(values.isna().sum()),
                "unique": int(values.nunique(dropna=True)),
                "minimum": values.min(),
                "maximum": values.max(),
            }
        )
    datetime = pd.DataFrame(
        datetime_rows,
        columns=["column", "count", "missing_count", "unique", "minimum", "maximum"],
    ).set_index("column")

    attention_rows: list[dict[str, object]] = []
    for column in data.columns:
        fraction = float(missing_fraction[column])
        if fraction > missing_threshold:
            attention_rows.append(
                {"column": column, "issue": "high_missingness", "detail": fraction}
            )
    for column in numeric_columns:
        values = pd.to_numeric(data[column], errors="coerce").dropna()
        variance = float(values.var(ddof=0)) if len(values) else np.nan
        if np.isfinite(variance) and variance <= near_zero_variance:
            attention_rows.append(
                {"column": column, "issue": "near_zero_variance", "detail": variance}
            )
    for column in categorical_columns:
        proportions = data[column].value_counts(dropna=False, normalize=True)
        largest = float(proportions.max()) if not proportions.empty else np.nan
        if np.isfinite(largest) and largest >= dominant_category:
            attention_rows.append(
                {"column": column, "issue": "dominant_category", "detail": largest}
            )
    attention = pd.DataFrame(
        attention_rows, columns=["column", "issue", "detail"]
    )

    return {
        "shape": data.shape,
        "dtypes": data.dtypes.astype(str).rename("dtype").to_frame(),
        "missing": pd.DataFrame(
            {
                "missing_count": missing_count.astype(int),
                "missing_fraction": missing_fraction.astype(float),
            }
        ),
        "numeric": numeric,
        "categorical": categorical,
        "datetime": datetime,
        "attention": attention,
    }
