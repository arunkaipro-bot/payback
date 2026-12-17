import pandas as pd
import numpy as np
from pathlib import Path

RAW = Path(r"C:\Users\aruns\payback\data\raw")
df = pd.read_csv(RAW / "train.csv", parse_dates=["Date"])
print("shape:", df.shape)
print("dtypes:\n", df.dtypes)
print("date range:", df.Date.min().date(), "->", df.Date.max().date(), "| days:", df.Date.nunique())
print("stores:", df.Store.nunique())
print("\nOpen counts:\n", df.Open.value_counts())
print("\nPromo counts (all):\n", df.Promo.value_counts())
print("\nPromo among open:\n", df[df.Open == 1].Promo.value_counts())
print("\nStateHoliday:\n", df.StateHoliday.value_counts())
print("\nSchoolHoliday:\n", df.SchoolHoliday.value_counts())
print("\nSales describe (open):\n", df.loc[df.Open == 1, "Sales"].describe())
print("\nSales zero where open:", int(((df.Open == 1) & (df.Sales == 0)).sum()))

# promo runs per store
d = df.sort_values(["Store", "Date"]).copy()
d["prev"] = d.groupby("Store")["Promo"].shift()
d["new_run"] = (d.Promo == 1) & (d.prev != 1)
print("\npromo run starts:", int(d.new_run.sum()))

# run lengths
runs = []
for store, g in d.groupby("Store", sort=False):
    p = g.Promo.to_numpy()
    dates = g.Date.to_numpy()
    i = 0
    n = len(p)
    while i < n:
        if p[i] == 1:
            j = i
            while j + 1 < n and p[j + 1] == 1:
                j += 1
            runs.append((store, dates[i], dates[j], j - i + 1))
            i = j + 1
        else:
            i += 1
runs = pd.DataFrame(runs, columns=["Store", "start", "end", "length"])
print("\nruns:", len(runs))
print(runs.length.value_counts().head(12))
print("\nruns length>=2:", int((runs.length >= 2).sum()))
print("runs length>=3:", int((runs.length >= 3).sum()))

# promo mix by day of week
print("\npromo rate by DOW (open days):\n", df[df.Open == 1].groupby("DayOfWeek").Promo.mean().round(3))
print("\nmean sales open promo vs not:")
print(df[df.Open == 1].groupby("Promo").Sales.mean().round(1))
