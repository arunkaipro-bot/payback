"""Promotion events: contiguous runs of promo-open days for a store."""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

RUN_COLS = ["Store", "start", "end", "days"]


def find_promo_runs(
    df: pd.DataFrame,
    min_days: int = 2,
    open_only: bool = False,
) -> pd.DataFrame:
    """Return one row per contiguous promotion run per store.

    A run is consecutive calendar days where Promo == 1. By default the run
    is defined on the flag alone, so a single closed day inside a promo week
    does not split it; consumers count open days separately via `days_used`.
    Pass open_only=True to require the store to be open on every day of the
    run instead.

    The input must be sorted by Store and Date.
    """
    work = df.sort_values(["Store", "Date"]).reset_index(drop=True)

    promo = work["Promo"].eq(1)
    if open_only:
        promo &= work["Open"].eq(1)

    new_store = work["Store"].ne(work["Store"].shift())
    changed = promo.ne(promo.shift()) | new_store
    run_id = changed.cumsum()

    runs = (
        work.loc[promo]
        .assign(_run=run_id[promo])
        .groupby("_run", sort=False)
        .agg(
            Store=("Store", "first"),
            start=("Date", "min"),
            end=("Date", "max"),
            days=("Date", "size"),
        )
        .reset_index(drop=True)
    )

    runs = runs.loc[runs["days"] >= min_days].reset_index(drop=True)
    return runs[RUN_COLS]


@dataclass(frozen=True)
class EventSummary:
    n_events: int
    median_days: float
    most_common_length: int


def summarise_runs(runs: pd.DataFrame) -> EventSummary:
    if runs.empty:
        return EventSummary(0, 0.0, 0)
    return EventSummary(
        n_events=int(len(runs)),
        median_days=float(runs["days"].median()),
        most_common_length=int(runs["days"].mode().iloc[0]),
    )
