"""The baseline: what sales would have been if the promotion had not run.

This module is the product. A promotion's measured "uplift" is only ever as
good as the counterfactual it is measured against, so the baseline is kept
boring, transparent and testable:

    baseline(store, day-of-week, date)
        = median Sales on nearby *non-promo*, open, non-holiday days
          for the same store and the same day of week,
          within +/- `window_days` of the target date.

Why median and not mean: retail sales have fat right tails (holiday weeks,
local events). A median over the window is not dragged by one freak day.
Why same day of week: Saturday is structurally different from Tuesday, and
in this dataset promotions never run at weekends, so comparing a promo day
with a pooled all-days average would invent uplift out of day-of-week mix.

Data quality guards, all deliberate:
  * Promo == 1 days are never candidates (they cannot be their own baseline).
  * Closed days (Open == 0) are never candidates and never targets.
  * State holidays are excluded from candidates.
  * Non-positive sales on an open day are excluded from candidates.
  * If fewer than `min_obs` candidates exist in the window, the window is
    doubled once; if still too few, the baseline is NaN and the day is
    reported as insufficient_data rather than guessed.
"""

from __future__ import annotations

from collections.abc import Iterable

import numpy as np
import pandas as pd

DEFAULT_WINDOW_DAYS = 28
DEFAULT_MIN_OBS = 3


class BaselineIndex:
    """Pre-indexed candidate sales for fast baseline lookups."""

    def __init__(
        self,
        df: pd.DataFrame,
        window_days: int = DEFAULT_WINDOW_DAYS,
        min_obs: int = DEFAULT_MIN_OBS,
    ) -> None:
        self.window_days = int(window_days)
        self.min_obs = int(min_obs)

        cand = df.loc[
            df["Promo"].eq(0)
            & df["Open"].eq(1)
            & (~df["is_holiday"])
            & df["Sales"].gt(0),
            ["Store", "DayOfWeek", "Date", "Sales"],
        ].copy()
        cand["_day"] = cand["Date"].map(lambda d: d.toordinal())

        self._days: dict[tuple[int, int], np.ndarray] = {}
        self._sales: dict[tuple[int, int], np.ndarray] = {}
        for (store, dow), g in cand.groupby(["Store", "DayOfWeek"], sort=False):
            g = g.sort_values("_day")
            self._days[(int(store), int(dow))] = g["_day"].to_numpy(dtype=np.int64)
            self._sales[(int(store), int(dow))] = g["Sales"].to_numpy(dtype=np.float64)

    def baseline(self, store: int, dow: int, day: int) -> float:
        days = self._days.get((store, dow))
        if days is None:
            return float("nan")
        sales = self._sales[(store, dow)]

        for window in (self.window_days, self.window_days * 2):
            lo = int(np.searchsorted(days, day - window, side="left"))
            hi = int(np.searchsorted(days, day + window, side="right"))
            if hi - lo >= self.min_obs:
                return float(np.median(sales[lo:hi]))
        return float("nan")


def placebo_error(
    df: pd.DataFrame,
    index: BaselineIndex,
    n: int = 5000,
    seed: int = 42,
) -> pd.DataFrame:
    """Run the baseline on non-promo days and see how wrong it is.

    A promo-day baseline cannot be checked against "what actually happened",
    because on promo days the promotion really did happen. But the identical
    procedure can be applied to ordinary non-promo days, where we *do* know
    the outcome. That error is the noise floor: any measured uplift smaller
    than this is indistinguishable from the baseline simply being wrong.

    Returns one row per sampled day with `error = (actual - baseline)/baseline`.
    """
    pool = df.loc[
        df["Promo"].eq(0) & df["Open"].eq(1) & (~df["is_holiday"]) & df["Sales"].gt(0),
        ["Store", "DayOfWeek", "Date", "Sales"],
    ]
    if len(pool) == 0:
        return pd.DataFrame(columns=["Store", "Date", "actual", "baseline", "error"])

    take = min(n, len(pool))
    sample = pool.sample(n=take, random_state=seed)

    rows = []
    ordinals = sample["Date"].map(lambda d: d.toordinal()).to_numpy()
    for store, dow, day, sales in zip(
        sample["Store"].to_numpy(), sample["DayOfWeek"].to_numpy(), ordinals, sample["Sales"].to_numpy()
    ):
        b = index.baseline(int(store), int(dow), int(day))
        rows.append((int(store), int(dow), int(day), float(sales), b))

    out = pd.DataFrame(rows, columns=["Store", "DayOfWeek", "day", "actual", "baseline"])
    out["error"] = (out["actual"] - out["baseline"]) / out["baseline"]
    return out.dropna(subset=["baseline"]).reset_index(drop=True)


def summarise_placebo(err: pd.DataFrame) -> dict:
    if err.empty:
        return {"n": 0}
    e = err["error"].to_numpy()
    return {
        "n": int(len(e)),
        "mape": float(np.mean(np.abs(e))),
        "median_abs_error": float(np.median(np.abs(e))),
        "p90_abs_error": float(np.quantile(np.abs(e), 0.90)),
        "bias": float(np.mean(e)),
    }
