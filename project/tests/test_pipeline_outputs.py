from datetime import date

import pandas as pd


def test_raw_snapshot_excludes_the_current_incomplete_daily_bar():
    snapshot = pd.read_csv("data/raw/spy_daily.csv", parse_dates=["date"])

    assert snapshot["date"].max().date() < date.today()
