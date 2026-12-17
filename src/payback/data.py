"""Loading and cleaning the store-day sales data."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

REQUIRED = [
    "Store",
    "DayOfWeek",
    "Date",
    "Sales",
    "Customers",
    "Open",
    "Promo",
    "StateHoliday",
    "SchoolHoliday",
]


def load_sales(path: str | Path) -> pd.DataFrame:
    """Load train.csv into a clean, sorted frame.

    Cleaning rules (each one is a real quirk of the Rossmann file):
      * StateHoliday is read as text because pandas otherwise infers mixed
        int/str types; "0" and 0 both mean "not a holiday".
      * Rows are sorted by Store and Date so run detection is correct.
      * Nothing is dropped here. Filtering is the caller's decision so the
        analysis can report how many rows each rule removes.
    """
    df = pd.read_csv(
        path,
        parse_dates=["Date"],
        dtype={"StateHoliday": "string"},
    )
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError(f"missing columns: {missing}")

    df["StateHoliday"] = df["StateHoliday"].fillna("0").astype(str).str.lower()
    df["is_holiday"] = df["StateHoliday"].ne("0")
    df = df.sort_values(["Store", "Date"]).reset_index(drop=True)
    return df


def load_stores(path: str | Path) -> pd.DataFrame:
    return pd.read_csv(path)


def data_quality(df: pd.DataFrame) -> dict:
    """Counts that belong in the README so nobody has to trust a filter blindly."""
    open_rows = df["Open"] == 1
    return {
        "rows": int(len(df)),
        "stores": int(df["Store"].nunique()),
        "days": int(df["Date"].nunique()),
        "date_min": str(df["Date"].min().date()),
        "date_max": str(df["Date"].max().date()),
        "closed_rows": int((~open_rows).sum()),
        "open_zero_sales": int((open_rows & (df["Sales"] <= 0)).sum()),
        "holiday_rows": int(df["is_holiday"].sum()),
    }
