import numpy as np
import pandas as pd
import pytest

from payback.analysis import analyse_events
from payback.baseline import BaselineIndex
from payback.events import find_promo_runs


def _synthetic():
    dates = pd.date_range("2020-01-01", "2020-04-30", freq="D")
    promo_week = pd.date_range("2020-02-03", "2020-02-07", freq="D")  # Mon-Fri
    rows = []
    for d in dates:
        dow = d.day_of_week + 1  # Mon=1 .. Sun=7
        if dow == 7:  # closed Sundays
            rows.append((1, d, dow, 0, 0, 0, 0))
            continue
        in_promo = d in promo_week
        rows.append((1, d, dow, 130 if in_promo else 100, 1, 1 if in_promo else 0, 0))
    df = pd.DataFrame(rows, columns=["Store", "Date", "DayOfWeek", "Sales", "Open", "Promo", "hol"])
    df["is_holiday"] = df["hol"].astype(bool)
    return df


def test_known_uplift_and_zero_dip():
    df = _synthetic()
    runs = find_promo_runs(df, min_days=2)
    index = BaselineIndex(df, window_days=28, min_obs=3)
    result = analyse_events(df, runs, index)

    assert len(result) == 1
    row = result.iloc[0]
    # promo week: 5 days at 130 vs baseline 100 -> +30%
    assert row["promo_days_used"] == 5
    assert row["uplift_pct"] == pytest.approx(0.30, abs=1e-9)
    # post-promo week is back to baseline -> no dip
    assert row["dip_days_used"] >= 3
    assert abs(row["dip_pct"]) < 1e-9
    assert row["net_pct"] == pytest.approx(0.30, abs=1e-9)
    # at 20% discount / 30% margin, a 30% uplift cannot pay back
    assert row["verdict"] == "did_not_pay_back"
    assert row["breakeven_margin"] == pytest.approx(0.20 * 1.3 / 0.3, abs=1e-9)


def test_dip_reduces_net_uplift():
    df = _synthetic()
    # make the week after the promo 10% below baseline (Sat 8th through Fri 14th;
    # Sunday 9th is closed in the fixture)
    after = pd.date_range("2020-02-08", "2020-02-14", freq="D")
    mask = df["Date"].isin(after)
    df.loc[mask, "Sales"] = 90

    runs = find_promo_runs(df, min_days=2)
    index = BaselineIndex(df, window_days=28, min_obs=3)
    row = analyse_events(df, runs, index).iloc[0]

    assert row["dip_days_used"] == 6
    assert row["dip_pct"] == pytest.approx(-0.10, abs=1e-6)
    # net = (5*30 + 6*(-10)) / (5*100) = 90/500 = +18%
    assert row["net_pct"] == pytest.approx(0.18, abs=1e-6)
