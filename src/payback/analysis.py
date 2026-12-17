"""Event-level analysis: uplift, post-promo dip, net effect, verdict."""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from .baseline import BaselineIndex
from .money import (
    DID_NOT_PAY_BACK,
    INSUFFICIENT_DATA,
    PAID_BACK,
    break_even_margin,
    paid_back_share,
    required_discount,
    verdict,
)

REFERENCE_DISCOUNT = 0.20
REFERENCE_MARGIN = 0.30
DISCOUNT_GRID = (0.10, 0.15, 0.20, 0.25, 0.30)
MARGIN_GRID = (0.20, 0.25, 0.30, 0.35)
DEFAULT_DIP_DAYS = 7
DEFAULT_DIP_MIN_DAYS = 3


@dataclass
class EventResult:
    Store: int
    start: pd.Timestamp
    end: pd.Timestamp
    days: int
    promo_days_used: int
    baseline_sum: float
    actual_sum: float
    uplift_abs: float
    uplift_pct: float
    dip_days_used: int
    dip_abs: float
    dip_pct: float
    net_pct: float
    breakeven_margin: float
    max_discount: float
    verdict: str


@dataclass
class AnalysisConfig:
    discount: float = REFERENCE_DISCOUNT
    margin: float = REFERENCE_MARGIN
    dip_days: int = DEFAULT_DIP_DAYS
    dip_min_days: int = DEFAULT_DIP_MIN_DAYS
    min_promo_days: int = 3
    discount_grid: tuple[float, ...] = DISCOUNT_GRID
    margin_grid: tuple[float, ...] = MARGIN_GRID


def analyse_events(
    df: pd.DataFrame,
    runs: pd.DataFrame,
    index: BaselineIndex,
    config: AnalysisConfig | None = None,
) -> pd.DataFrame:
    """Compute uplift, dip, net effect and verdict for every promo run."""
    cfg = config or AnalysisConfig()

    # Pre-slice per store: ordinals and flag arrays.
    store_arrays: dict[int, dict[str, np.ndarray]] = {}
    for store, g in df.groupby("Store", sort=False):
        g = g.sort_values("Date")
        store_arrays[int(store)] = {
            "day": g["Date"].map(lambda d: d.toordinal()).to_numpy(dtype=np.int64),
            "dow": g["DayOfWeek"].to_numpy(dtype=np.int64),
            "sales": g["Sales"].to_numpy(dtype=np.float64),
            "promo": g["Promo"].to_numpy(dtype=np.int64),
            "open": g["Open"].to_numpy(dtype=np.int64),
            "hol": g["is_holiday"].to_numpy(dtype=bool),
        }

    rows: list[EventResult] = []

    run_store = runs["Store"].to_numpy()
    run_start = runs["start"].map(lambda d: d.toordinal()).to_numpy(dtype=np.int64)
    run_end = runs["end"].map(lambda d: d.toordinal()).to_numpy(dtype=np.int64)
    run_days = runs["days"].to_numpy(dtype=np.int64)

    for i in range(len(runs)):
        store = int(run_store[i])
        s = int(run_start[i])
        e = int(run_end[i])
        arr = store_arrays.get(store)
        if arr is None:
            continue

        day = arr["day"]
        in_run = (day >= s) & (day <= e)
        promo_mask = in_run & (arr["promo"] == 1) & (arr["open"] == 1) & (~arr["hol"]) & (arr["sales"] > 0)

        idx = np.where(promo_mask)[0]
        if len(idx) < cfg.min_promo_days:
            rows.append(
                EventResult(
                    store, pd.Timestamp.fromordinal(s),
                    pd.Timestamp.fromordinal(e), int(run_days[i]),
                    int(len(idx)), np.nan, np.nan, np.nan, np.nan,
                    0, np.nan, np.nan, np.nan, np.nan, np.nan, INSUFFICIENT_DATA,
                )
            )
            continue

        dow_p = arr["dow"][idx]
        sales_p = arr["sales"][idx]
        day_p = day[idx]
        base_p = np.array(
            [index.baseline(store, int(dw), int(dy)) for dw, dy in zip(dow_p, day_p)],
            dtype=np.float64,
        )
        ok = ~np.isnan(base_p)
        if ok.sum() < cfg.min_promo_days:
            rows.append(
                EventResult(
                    store, pd.Timestamp.fromordinal(s),
                    pd.Timestamp.fromordinal(e), int(run_days[i]),
                    int(ok.sum()), np.nan, np.nan, np.nan, np.nan,
                    0, np.nan, np.nan, np.nan, np.nan, np.nan, INSUFFICIENT_DATA,
                )
            )
            continue

        base_sum = float(base_p[ok].sum())
        actual_sum = float(sales_p[ok].sum())
        uplift_abs = actual_sum - base_sum
        uplift_pct = uplift_abs / base_sum

        # Post-promo window: the `dip_days` calendar days after the run ends.
        post_mask = (
            (day > e)
            & (day <= e + cfg.dip_days)
            & (arr["promo"] == 0)
            & (arr["open"] == 1)
            & (~arr["hol"])
            & (arr["sales"] > 0)
        )
        pidx = np.where(post_mask)[0]

        dip_abs = np.nan
        dip_pct = np.nan
        dip_used = 0
        net_pct = np.nan
        if len(pidx) >= cfg.dip_min_days:
            dow_q = arr["dow"][pidx]
            sales_q = arr["sales"][pidx]
            day_q = day[pidx]
            base_q = np.array(
                [index.baseline(store, int(dw), int(dy)) for dw, dy in zip(dow_q, day_q)],
                dtype=np.float64,
            )
            okq = ~np.isnan(base_q)
            dip_used = int(okq.sum())
            if dip_used >= cfg.dip_min_days:
                dip_base_sum = float(base_q[okq].sum())
                dip_abs = float(sales_q[okq].sum()) - dip_base_sum
                dip_pct = dip_abs / dip_base_sum
                net_pct = (uplift_abs + dip_abs) / base_sum

        # Money metrics operate on the net uplift when the dip is measurable,
        # and on the promo-week uplift only when it is not (flagged in the
        # `dip_days_used` column so the two can be separated in reporting).
        basis = net_pct if not np.isnan(net_pct) else uplift_pct
        be = break_even_margin(cfg.discount, basis)
        md = required_discount(cfg.margin, basis)

        rows.append(
            EventResult(
                store,
                pd.Timestamp.fromordinal(s),
                pd.Timestamp.fromordinal(e),
                int(run_days[i]),
                int(ok.sum()),
                base_sum,
                actual_sum,
                uplift_abs,
                uplift_pct,
                dip_used,
                dip_abs,
                dip_pct,
                net_pct,
                be,
                md,
                verdict(basis, cfg.discount, cfg.margin),
            )
        )

    out = pd.DataFrame([r.__dict__ for r in rows])
    if out.empty:
        return out
    # extra derived columns
    out["naive_positive"] = out["uplift_pct"] > 0
    out["paid_back_share"] = [
        paid_back_share(u, list(cfg.discount_grid), list(cfg.margin_grid))
        if not np.isnan(u)
        else np.nan
        for u in out["net_pct"]
    ]
    return out
