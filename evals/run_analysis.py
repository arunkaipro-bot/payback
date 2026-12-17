"""Run the full evaluation and write the published results.

Usage:
    python evals/run_analysis.py [--limit N]

Outputs (evals/results/):
    events-v1.csv.gz   one row per promo run
    metrics-v1.csv     headline metrics, one row each
    sensitivity-v1.csv promo-paid-back share by (discount x margin)
    summary-v1.md      human-readable summary with the misses called out
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from payback.analysis import (  # noqa: E402
    AnalysisConfig,
    DISCOUNT_GRID,
    MARGIN_GRID,
    REFERENCE_DISCOUNT,
    REFERENCE_MARGIN,
    analyse_events,
)
from payback.baseline import BaselineIndex, placebo_error, summarise_placebo  # noqa: E402
from payback.data import data_quality, load_sales, load_stores  # noqa: E402
from payback.events import find_promo_runs, summarise_runs  # noqa: E402
from payback.money import verdict  # noqa: E402

RESULTS = ROOT / "evals" / "results"


def pct(x: float, digits: int = 1) -> str:
    return f"{100 * x:.{digits}f}%"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0, help="limit stores for a quick run")
    args = ap.parse_args()

    RESULTS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()

    df = load_sales(ROOT / "data" / "raw" / "train.csv")
    store = load_stores(ROOT / "data" / "raw" / "store.csv")
    if args.limit:
        keep = sorted(df["Store"].unique())[: args.limit]
        df = df[df["Store"].isin(keep)].reset_index(drop=True)

    q = data_quality(df)
    print(f"loaded {q['rows']:,} rows, {q['stores']} stores, {q['days']} days ({time.time()-t0:.1f}s)")

    runs = find_promo_runs(df, min_days=2)
    rsum = summarise_runs(runs)
    print(f"promo runs: {rsum.n_events:,}  most common length: {rsum.most_common_length} days")

    index = BaselineIndex(df, window_days=28, min_obs=3)
    cfg = AnalysisConfig()

    events = analyse_events(df, runs, index, cfg)
    print(f"analysed {len(events):,} events ({time.time()-t0:.1f}s)")

    placebo = placebo_error(df, index, n=5000, seed=42)
    pl = summarise_placebo(placebo)

    events.to_csv(RESULTS / "events-v1.csv.gz", index=False, compression="gzip")

    ev = events
    with_uplift = ev[np.isfinite(ev["uplift_pct"])]
    with_dip = ev[np.isfinite(ev["dip_pct"])]
    with_net = ev[np.isfinite(ev["net_pct"])]

    naive_pos = with_net[with_net["uplift_pct"] > 0]
    naive_fp = naive_pos[naive_pos["verdict"] != "paid_back"]

    # How many of the never-actually-profitable promotions would a naive
    # "sales went up, so it worked" review have approved?
    naive_pos_all = with_dip[with_dip["uplift_pct"] > 0]

    # sensitivity grid on the net-measurable events
    sens = []
    for d in DISCOUNT_GRID:
        row = {"discount": d}
        for m in MARGIN_GRID:
            row[f"m{int(m*100)}"] = float(
                np.mean([verdict(u, d, m) == "paid_back" for u in with_net["net_pct"]])
            )
        sens.append(row)
    sens_df = pd.DataFrame(sens)
    sens_df.to_csv(RESULTS / "sensitivity-v1.csv", index=False)

    # grid share per event
    grid_share = with_net["paid_back_share"].to_numpy()

    metrics = [
        ("rows", q["rows"], "", "store-day rows loaded"),
        ("stores", q["stores"], "", "unique stores"),
        ("days", q["days"], "", "unique dates"),
        ("date_min", q["date_min"], "", ""),
        ("date_max", q["date_max"], "", ""),
        ("open_zero_sales", q["open_zero_sales"], "", "open days with non-positive sales (excluded)"),
        ("holiday_rows", q["holiday_rows"], "", "state holiday rows (excluded from candidates)"),
        ("promo_runs", rsum.n_events, "", "contiguous promo runs, >=2 days"),
        ("events_with_uplift", len(with_uplift), "", "promo days vs baseline computable"),
        ("events_with_dip", len(with_dip), "", "clean post-promo window measurable"),
        ("events_insufficient", int((ev["verdict"] == "insufficient_data").sum()), "", "no usable baseline"),
        ("placebo_n", pl.get("n", 0), "", "non-promo days used to measure baseline error"),
        ("placebo_mape", pl.get("mape", np.nan), "", "mean absolute % error of baseline on non-promo days"),
        ("placebo_median_abs_error", pl.get("median_abs_error", np.nan), "", ""),
        ("placebo_p90_abs_error", pl.get("p90_abs_error", np.nan), "", ""),
        ("placebo_bias", pl.get("bias", np.nan), "", "positive = baseline under-predicts"),
        ("uplift_median", float(with_uplift["uplift_pct"].median()), "", "median in-promo uplift vs baseline"),
        ("uplift_p25", float(with_uplift["uplift_pct"].quantile(0.25)), "", ""),
        ("uplift_p75", float(with_uplift["uplift_pct"].quantile(0.75)), "", ""),
        ("share_uplift_positive", float((with_uplift["uplift_pct"] > 0).mean()), "", "naive read: sales went up"),
        ("dip_median", float(with_dip["dip_pct"].median()), "", "median post-promo dip (negative = dip)"),
        ("share_dip_negative", float((with_dip["dip_pct"] < 0).mean()), "", "share of events with a measurable dip"),
        ("net_median", float(with_net["net_pct"].median()), "", "promo + post window net vs promo baseline"),
        ("net_mean", float(with_net["net_pct"].mean()), "", ""),
        ("share_net_positive", float((with_net["net_pct"] > 0).mean()), "", ""),
        ("verdict_paid_back", int((with_net["verdict"] == "paid_back").sum()), len(with_net), f"at {int(REFERENCE_DISCOUNT*100)}% discount / {int(REFERENCE_MARGIN*100)}% margin"),
        ("verdict_broke_even", int((with_net["verdict"] == "broke_even").sum()), len(with_net), ""),
        ("verdict_did_not_pay_back", int((with_net["verdict"] == "did_not_pay_back").sum()), len(with_net), ""),
        ("verdict_paid_back_share", float((with_net["verdict"] == "paid_back").mean()), "", ""),
        ("naive_positive_n", len(naive_pos_all), len(with_dip), "events where in-promo sales rose"),
        ("naive_false_positives", len(naive_fp), len(naive_pos), "naive-positive events that did not pay back at reference"),
        ("naive_false_positive_rate", float(len(naive_fp) / len(naive_pos)) if len(naive_pos) else np.nan, "", "share of naive approvals that failed payback"),
        ("breakeven_margin_median_at_20pct_discount", float(with_net.loc[np.isfinite(with_net["breakeven_margin"]), "breakeven_margin"].median()), "", "gross margin needed to break even"),
        ("max_discount_median_at_30pct_margin", float(with_net["max_discount"].median()), "", "largest average discount that still pays back"),
        ("share_breaks_even_below_10pct_discount", float((with_net["max_discount"] >= 0.10).mean()), "", "events that pay back at 30% margin if discount <= 10%"),
        ("grid_paid_back_share_mean", float(np.nanmean(grid_share)), "", "mean share of 20 discount x margin cells that pay back"),
        ("grid_paid_back_share_zero", float(np.mean(grid_share == 0)), "", "events that never pay back on any assumption"),
    ]

    metrics_df = pd.DataFrame(metrics, columns=["metric", "value", "denominator", "notes"])
    metrics_df.to_csv(RESULTS / "metrics-v1.csv", index=False)

    n_total = len(ev)
    n_net = len(with_net)
    lines = []
    lines.append("# Payback — evaluation summary v1\n")
    lines.append(f"Run: {time.strftime('%Y-%m-%d %H:%M')} | stores: {q['stores']:,} | days: {q['days']} | "
                 f"{q['date_min']} to {q['date_max']}\n")
    lines.append(f"Events: {n_total:,} promo runs (>=2 days). With measurable uplift: {len(with_uplift):,}. "
                 f"With a clean post-promo window: {len(with_dip):,}. With net measurable: {n_net:,}.\n")
    lines.append("\n## Headline\n")
    lines.append(f"- Median in-promo uplift vs baseline: **{pct(with_uplift['uplift_pct'].median())}** "
                 f"(IQR {pct(with_uplift['uplift_pct'].quantile(0.25))} to {pct(with_uplift['uplift_pct'].quantile(0.75))}).")
    lines.append(f"- Share of events where sales rose in the promo: **{pct((with_uplift['uplift_pct']>0).mean())}**.")
    lines.append(f"- Median post-promo dip (measurable events): **{pct(with_dip['dip_pct'].median())}**; "
                 f"{pct((with_dip['dip_pct']<0).mean())} of events show a dip.")
    lines.append(f"- Median net effect (promo + post window): **{pct(with_net['net_pct'].median())}**; "
                 f"{pct((with_net['net_pct']>0).mean())} positive.")
    lines.append(f"- At {int(REFERENCE_DISCOUNT*100)}% discount / {int(REFERENCE_MARGIN*100)}% margin: "
                 f"**{int((with_net['verdict']=='paid_back').sum()):,} of {n_net:,}** paid back "
                 f"({pct((with_net['verdict']=='paid_back').mean())}); "
                 f"{int((with_net['verdict']=='did_not_pay_back').sum()):,} did not.")
    lines.append(f"- **Naive false positives**: of {len(naive_pos):,} events where in-promo sales rose, "
                 f"{len(naive_fp):,} (**{pct(len(naive_fp)/len(naive_pos)) if len(naive_pos) else 'n/a'}**) did not pay back.")
    lines.append(f"- Median break-even gross margin at 20% discount: **{pct(with_net.loc[np.isfinite(with_net['breakeven_margin']),'breakeven_margin'].median(),1)}**.")
    lines.append(f"- Median maximum defensible discount at 30% margin: **{pct(with_net['max_discount'].median())}**.")
    lines.append(f"- Mean share of the 20-cell assumption grid on which an event pays back: **{pct(float(np.nanmean(grid_share)))}**; "
                 f"{pct(float(np.mean(grid_share==0)))} of events never pay back on any cell.")
    lines.append("\n## Baseline honesty check (placebo)\n")
    lines.append(f"The same baseline applied to {pl.get('n',0):,} ordinary non-promo days: "
                 f"MAPE **{pct(pl.get('mape', float('nan')))}**, median abs error {pct(pl.get('median_abs_error', float('nan')))}, "
                 f"p90 {pct(pl.get('p90_abs_error', float('nan')))}, bias {pct(pl.get('bias', float('nan')))}. "
                 f"Any measured uplift smaller than this is indistinguishable from baseline noise.\n")
    lines.append("\n## Sensitivity — share of events that pay back\n")
    head = "| Discount | " + " | ".join(f"Margin {int(m*100)}%" for m in MARGIN_GRID) + " |"
    sep = "|---" * (len(MARGIN_GRID) + 1) + "|"
    lines.append(head)
    lines.append(sep)
    for _, r in sens_df.iterrows():
        cells = [f"{int(r['discount']*100)}%"] + [pct(float(r[f"m{int(m*100)}"])) for m in MARGIN_GRID]
        lines.append("| " + " | ".join(cells) + " |")
    lines.append("\n")
    lines.append("\n## What this does not know\n")
    lines.append("- Discount depth: not present in the data. All money figures are conditional on the stated discount.")
    lines.append("- Gross margin: not present in the data. 30% is an assumption, not a measurement.")
    lines.append("- Basket size, halo, traffic effects: not observable in store-day sales.")
    lines.append("- Events without a clean post-promo window are excluded from net figures "
                 f"({n_total - n_net:,} of {n_total:,}).")
    (RESULTS / "summary-v1.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"\nwrote results to {RESULTS} ({time.time()-t0:.1f}s)\n")
    print("\n".join(lines[:40]))


if __name__ == "__main__":
    main()
