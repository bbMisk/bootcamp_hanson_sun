import pandas as pd
import pytest

from src.eda import eda_summary


def sample_frame() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "date": pd.date_range("2026-01-01", periods=4, freq="D"),
            "constant": [5.0, 5.0, 5.0, 5.0],
            "return": [1.0, 2.0, None, 4.0],
            "region": ["North", "North", "North", "South"],
        }
    )


def test_eda_summary_profiles_numeric_categorical_and_datetime_columns():
    result = eda_summary(sample_frame())

    assert result["shape"] == (4, 4)
    assert result["numeric"].index.tolist() == ["constant", "return"]
    assert result["numeric"].loc["return", "missing_count"] == 1
    assert result["numeric"].loc["return", "median"] == pytest.approx(2.0)
    north = result["categorical"].query(
        "column == 'region' and value == 'North'"
    ).iloc[0]
    assert north["count"] == 3
    assert north["proportion"] == pytest.approx(0.75)
    assert result["datetime"].loc["date", "minimum"] == pd.Timestamp("2026-01-01")
    assert result["datetime"].loc["date", "maximum"] == pd.Timestamp("2026-01-04")


def test_eda_summary_flags_columns_that_need_attention_without_mutating_input():
    source = sample_frame()
    snapshot = source.copy(deep=True)

    result = eda_summary(
        source,
        missing_threshold=0.20,
        near_zero_variance=1e-12,
        dominant_category=0.70,
    )

    issues = set(zip(result["attention"]["column"], result["attention"]["issue"]))
    assert ("return", "high_missingness") in issues
    assert ("constant", "near_zero_variance") in issues
    assert ("region", "dominant_category") in issues
    pd.testing.assert_frame_equal(source, snapshot)


@pytest.mark.parametrize(
    ("parameter", "value"),
    [
        ("missing_threshold", -0.1),
        ("near_zero_variance", -1.0),
        ("dominant_category", 1.1),
    ],
)
def test_eda_summary_rejects_invalid_attention_thresholds(parameter, value):
    with pytest.raises(ValueError, match="threshold"):
        eda_summary(sample_frame(), **{parameter: value})
