"""Payback — a one-screen promotion review tool.

Run:  streamlit run app/streamlit_app.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from payback.analysis import AnalysisConfig, analyse_events  # noqa: E402
from payback.baseline import BaselineIndex  # noqa: E402
from payback.data import load_sales  # noqa: E402
from payback.events import find_promo_runs  # noqa: E402
from payback.money import (  # noqa: E402
    break_even_margin,
    paid_back_share,
    required_discount,
    verdict as classify,
)

DATA = ROOT / "data" / "raw" / "train.csv"

st.set_page_config(page_title="Payback", page_icon=":bar_chart:", layout="wide")


@st.cache_resource(show_spinner="Loading sales and building baselines...")
def load_everything():
    df = load_sales(DATA)
    index = BaselineIndex(df, window_days=28, min_obs=3)
    runs = find_promo_runs(df, min_days=2)
    return df, index, runs


if not DATA.exists():
    st.error(
        "No data found. Run `python scripts/download_data.py` first "
        "(downloads train.csv into data/raw/)."
    )
    st.stop()

df, index, runs = load_everything()

st.title("Payback")
st.caption(
    "Did the promotion pay for itself? A promotion-week baseline, a post-promo check, "
    "and the margin it would have needed."
)

# ---------------------------------------------------------------- controls
stores = sorted(runs["Store"].unique().tolist())
with st.sidebar:
    st.header("Review a promotion")
    store = st.selectbox("Store", stores, index=0)
    store_runs = runs[runs["Store"] == store].sort_values("start").reset_index(drop=True)
    labels = [
        f"{r.start:%Y-%m-%d}  ({int(r.days)} days)"
        for r in store_runs.itertuples()
    ]
    pick = st.selectbox("Promotion week", range(len(store_runs)), format_func=lambda i: labels[i])
    st.divider()
    discount = st.slider("Assumed average discount", 5, 40, 20, step=1) / 100
    margin = st.slider("Assumed gross margin", 15, 45, 30, step=1) / 100
    st.caption("Neither figure exists in the source data. They are assumptions you can move.")

cfg = AnalysisConfig(discount=discount, margin=margin)
one = store_runs.iloc[[pick]]
res = analyse_events(df[df["Store"] == store], one, index, cfg).iloc[0]

# ---------------------------------------------------------------- verdict
basis = res["net_pct"] if np.isfinite(res["net_pct"]) else res["uplift_pct"]
v = classify(basis, discount, margin)
label = {
    "paid_back": ("PAID BACK", "ok"),
    "broke_even": ("BROKE EVEN", "warning"),
    "did_not_pay_back": ("DID NOT PAY BACK", "error"),
    "insufficient_data": ("INSUFFICIENT DATA", "info"),
}[v][0]

col1, col2, col3, col4 = st.columns(4)
col1.metric("Uplift in promo week", f"{100 * res['uplift_pct']:.1f}%")
if np.isfinite(res["dip_pct"]):
    col2.metric("Post-promo effect (7 days)", f"{100 * res['dip_pct']:.1f}%")
else:
    col2.metric("Post-promo effect (7 days)", "not measurable")
col3.metric("Break-even margin", "n/a" if not np.isfinite(res["breakeven_margin"]) else f"{100 * res['breakeven_margin']:.1f}%")
col4.metric("Max discount at this margin", f"{100 * res['max_discount']:.1f}%")

if v == "paid_back":
    st.success(f"**{label}** — at a {int(discount*100)}% discount and {int(margin*100)}% margin, the uplift covers the discount.")
elif v == "broke_even":
    st.warning(f"**{label}** — this promotion sits right on the boundary at these assumptions.")
elif v == "did_not_pay_back":
    st.error(
        f"**{label}** — the promotion needed a **{100 * res['breakeven_margin']:.0f}% gross margin** "
        f"to break even at a {int(discount*100)}% discount (you assumed {int(margin*100)}%)."
    )
else:
    st.info("**INSUFFICIENT DATA** — fewer than three comparable days, so no baseline could be built.")

with st.expander("Show the working", expanded=True):
    c1, c2 = st.columns([3, 2])
    with c1:
        st.markdown(
            f"**Base:** {res['promo_days_used']} promo days, baseline total "
            f"{res['baseline_sum']:,.0f}, actual total {res['actual_sum']:,.0f} "
            f"({res['uplift_abs']:,.0f} above baseline)."
        )
        if np.isfinite(res["net_pct"]):
            st.markdown(
                f"**Post window:** {res['dip_days_used']} non-promo days in the 7 days after; "
                "net effect after that is "
                f"**{100 * res['net_pct']:.1f}%** against the promo-week baseline."
            )
        else:
            st.markdown(
                "**Post window:** not enough clean non-promo days after the run "
                "(likely followed by another promo or closed days). Net effect not computed; "
                "verdict is based on the promo-week uplift only."
            )
        st.markdown(
            "**Why the break-even margin?** Profit without promo = V·m. With promo = "
            "V·(1+u)·(m−d). Setting them equal gives m = d·(1+u)/u. The same inequality "
            "solved for discount is d = m·u/(1+u)."
        )
    with c2:
        st.markdown("**Assumption grid — does it pay back?**")
        disc_grid = (0.10, 0.15, 0.20, 0.25, 0.30)
        marg_grid = (0.20, 0.25, 0.30, 0.35)
        grid = pd.DataFrame(
            {
                f"Margin {int(m*100)}%": [
                    "yes" if classify(basis, d, m) == "paid_back" else ("edge" if classify(basis, d, m) == "broke_even" else "no")
                    for d in disc_grid
                ]
                for m in marg_grid
            },
            index=[f"Discount {int(d*100)}%" for d in disc_grid],
        )
        st.dataframe(grid, use_container_width=True)

st.divider()
st.caption(
    f"Verdict computed on: {'net effect after post-promo window' if np.isfinite(res['net_pct']) else 'promo-week uplift only'}. "
    f"Assumptions: discount {int(discount*100)}%, gross margin {int(margin*100)}% — both are inputs, not measurements. "
    "Store-day data only: basket size, traffic and halo effects are not visible here."
)
