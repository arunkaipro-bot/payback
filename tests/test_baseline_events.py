import numpy as np
import pandas as pd

from payback.baseline import BaselineIndex
from payback.events import find_promo_runs, summarise_runs


def _frame(rows):
    """rows: list of (store, date, dow, sales, open, promo, holiday)."""
    df = pd.DataFrame(rows, columns=["Store", "Date", "DayOfWeek", "Sales", "Open", "Promo", "hol"])
    df["Date"] = pd.to_datetime(df["Date"])
    df["is_holiday"] = df["hol"].astype(bool)
    return df.sort_values(["Store", "Date"]).reset_index(drop=True)


def test_runs_are_detected_and_gapped_runs_split():
    rows = []
    # store 1: promo on days 1-3, gap day 4, promo days 5-6, then nothing
    for i in range(1, 11):
        promo = 1 if i in (1, 2, 3, 5, 6) else 0
        rows.append((1, f"2020-01-{i:02d}", 1, 100, 1, promo, 0))
    # store 2: single promo day only (below min_days)
    rows.append((2, "2020-01-01", 1, 100, 1, 1, 0))
    rows.append((2, "2020-01-02", 1, 100, 1, 0, 0))
    df = _frame(rows)

    runs = find_promo_runs(df, min_days=2)
    s1 = runs[runs.Store == 1].reset_index(drop=True)
    assert len(s1) == 2
    assert s1.loc[0, "days"] == 3
    assert s1.loc[1, "days"] == 2
    assert (runs.Store == 2).sum() == 0

    summary = summarise_runs(runs)
    assert summary.n_events == 2


def test_closed_days_do_not_count_as_promo_days():
    rows = [
        (1, "2020-01-01", 1, 100, 1, 1, 0),
        (1, "2020-01-02", 1, 0, 0, 1, 0),   # closed but promo flag set
        (1, "2020-01-03", 1, 100, 1, 1, 0),
    ]
    df = _frame(rows)
    runs = find_promo_runs(df, min_days=1)
    assert len(runs) == 1
    assert runs.loc[0, "days"] == 3


def test_baseline_uses_only_non_promo_clean_days_same_dow():
    rows = []
    # Four Mondays: 100, 200, 300 are non-promo; promo day is Monday Jan 29.
    # Baselines for the promo Monday should be median(100, 200, 300) = 200.
    for i, (d, s) in enumerate(
        [("2020-01-06", 100), ("2020-01-13", 200), ("2020-01-20", 300), ("2020-01-27", 0)]
    ):
        promo = 1 if d == "2020-01-27" else 0
        rows.append((1, d, 1, s if not promo else 999, 1, promo, 0))
    df = _frame(rows)

    index = BaselineIndex(df, window_days=30, min_obs=2)
    day = pd.Timestamp("2020-01-27").toordinal()
    assert index.baseline(1, 1, day) == 200.0


def test_baseline_excludes_holidays_and_closed_and_zero_sales():
    rows = [
        (1, "2020-01-06", 1, 100, 1, 0, 0),
        (1, "2020-01-08", 3, 500, 1, 0, 0),
        (1, "2020-01-13", 1, 9000, 1, 0, 1),   # holiday -> excluded
        (1, "2020-01-20", 1, 0, 0, 0, 0),       # closed -> excluded
        (1, "2020-01-27", 1, 300, 1, 0, 0),
        (1, "2020-02-01", 6, 0, 1, 0, 0),       # open, zero sales -> excluded
    ]
    df = _frame(rows)
    index = BaselineIndex(df, window_days=40, min_obs=2)
    day = pd.Timestamp("2020-01-27").toordinal()
    # candidates for Monday: 100 and 300 only
    assert index.baseline(1, 1, day) == 200.0


def test_baseline_nan_when_too_few_observations():
    rows = [(1, "2020-01-06", 1, 100, 1, 0, 0)]
    df = _frame(rows)
    index = BaselineIndex(df, window_days=5, min_obs=3)
    assert np.isnan(index.baseline(1, 1, pd.Timestamp("2020-01-06").toordinal()))
