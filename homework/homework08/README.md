# Homework 08 — Exploratory Data Analysis

This submission profiles the processed SPY daily dataset produced by Stages 04–07 and
turns the findings into concrete hypotheses for feature engineering.

## Deliverables

- `homework08_exploratory-data-analysis_submission.ipynb` — executed notebook with
  numeric, categorical, datetime, distributional, relationship, time-series, and
  correlation analysis.
- `src/eda.py` — reusable `eda_summary(frame)` helper.
- `tests/test_eda.py` — contract and threshold tests for the helper.
- `data/raw/spy_daily_clean.csv` — fixed input snapshot through August 20, 2026.
- `reports/` — the four plots saved by the notebook.

## Main findings

- Daily log returns are heavy-tailed: skew is about -0.57 and kurtosis is about 14.47.
- Normalized intraday range correlates about 0.71 with absolute return.
- Volume correlates about 0.57 with absolute return but is strongly right-skewed.
- Volatility clusters into regimes; March 2020 is the dominant episode in this sample.
- The date axis is ordered and unique. Calendar gaps are weekends and market holidays,
  so rolling windows are defined in trading observations.

These findings motivate trailing-volatility, range, lagged-return, relative-volume, and
weekday-control features in Homework 09.

## Run

```bash
cd homework/homework08
python -m pytest tests -q
python -m jupyter nbconvert --execute --to notebook --inplace \
  --ExecutePreprocessor.kernel_name=fe-course \
  homework08_exploratory-data-analysis_submission.ipynb
```

## AI assistance

AI assistance was used to implement and verify this catch-up submission. Hanson should
review the outputs and confirm the interpretations before submitting the work.
