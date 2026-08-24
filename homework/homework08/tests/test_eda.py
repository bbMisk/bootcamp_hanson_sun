import pandas as pd
import pytest

from src.eda import eda_summary


def test_eda_summary_profiles_all_column_families_and_flags_attention_items():
    source = pd.DataFrame(
        {
            "date": pd.date_range("2026-01-01", periods=4, freq="D"),
            "constant": [1.0, 1.0, 1.0, 1.0],
            "value": [1.0, 2.0, None, 4.0],
            "group": ["A", "A", "A", "B"],
        }
    )

    result = eda_summary(
        source,
        missing_threshold=0.20,
        dominant_category=0.70,
    )

    assert result["numeric"].loc["value", "missing_count"] == 1
    assert result["categorical"].query("column == 'group'")["count"].sum() == 4
    assert result["datetime"].loc["date", "unique"] == 4
    issues = set(zip(result["attention"]["column"], result["attention"]["issue"]))
    assert ("constant", "near_zero_variance") in issues
    assert ("value", "high_missingness") in issues
    assert ("group", "dominant_category") in issues


def test_eda_summary_rejects_invalid_thresholds():
    with pytest.raises(ValueError, match="threshold"):
        eda_summary(pd.DataFrame({"x": [1, 2]}), missing_threshold=2.0)
