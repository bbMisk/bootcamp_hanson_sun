# Homework 09 — Feature Engineering

This submission converts the Homework 08 EDA into leakage-aware predictors for the SPY
five-trading-day volatility-risk monitor.

## Deliverables

- `homework09_feature-engineering_submission.ipynb` — executed feature rationale,
  target definition, correlation checks, and plots.
- `src/features.py` — reusable `add_volatility_features(frame)` helper.
- `tests/test_features.py` — time-order, non-mutation, target-window, and categorical
  encoding tests.
- `data/raw/spy_daily_clean.csv` — fixed Stage 08 input snapshot.
- `data/processed/spy_features.csv` and `.parquet` — reproducible feature outputs.
- `reports/` — feature-target diagnostics saved by the notebook.

## Feature and target contract

The target is annualized realized volatility over the next five trading returns. The
predictors use only information available at or before the forecast date:

- `return_lag_1` — prior daily log return.
- `trailing_vol_5d` — annualized realized volatility from the current and prior four
  returns.
- `intraday_range` — `(high - low) / close`.
- `volume_change_5d` — relative volume change across five observations.
- `weekday_*` — one-hot indicators for the nominal calendar category.

In the fixed homework snapshot, trailing volatility and intraday range have the strongest
linear relationships with the target. These are in-sample diagnostics, not performance
claims; Stage 10 must evaluate them on a time-ordered holdout.

## Run

```bash
cd homework/homework09
python -m pytest tests -q
python -m jupyter nbconvert --execute --to notebook --inplace \
  --ExecutePreprocessor.kernel_name=fe-course \
  homework09_feature-engineering_submission.ipynb
```

## AI assistance

AI assistance was used to implement and verify this catch-up submission. Hanson should
review the outputs and confirm the interpretations before submitting the work.
