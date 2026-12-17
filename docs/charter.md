# Charter — Payback

## Purpose

Give a category or retail operations manager a way to tell whether a promotion **paid for
itself**, rather than whether sales went up during it.

## Problem

Promotions are approved on in-period sales uplift. That number is almost always positive
(+40.4% median in this data), which makes it useless as an approval gate. It ignores:

1. the counterfactual — what sales would have been without the promotion;
2. the margin given away by the discount;
3. any pull-forward into the following week;
4. and the fact that neither the discount nor the margin is recorded in sales data.

## User and decision

- **User:** a category manager / retail operations lead with a promotion calendar and a margin target.
- **Decision:** run, extend, or stop a promotion — and at what maximum discount.
- **Success:** the tool returns a verdict, shows its working, and says plainly when the answer
  depends on assumptions it cannot observe.

## In scope (v1)

- Store-day promotion events from one public dataset (Rossmann Store Sales).
- A per-store, per-weekday median counterfactual baseline with a placebo validation.
- In-promo uplift, 7-day post-promo effect, net effect.
- Break-even margin, maximum defensible discount, verdict, 20-cell assumption grid.
- One-screen Streamlit tool.

## Out of scope

- Any ML forecasting model (v1).
- SKU-level analysis, basket composition, traffic, halo or cannibalisation effects.
- Real-time or multi-store optimisation.
- Pretending discount or margin are measured. They are inputs.

## Constraints

- Free, local, CPU-only, no API keys.
- Public data only; no proprietary retailer data.
- Every published number reproducible from a committed script and a documented dataset.
- A run of the full evaluation must finish in under a minute.

## Success criteria (v1)

| # | Criterion | Met? |
|---|---|---|
| 1 | Baseline validated on non-promo days (placebo, n=5,000) | ✅ MAPE 8.6% |
| 2 | At least 50,000 promotion events analysed | ✅ 77,580 |
| 3 | Results published including assumptions and misses | ✅ 7 of 64,743 paid back; no dip found |
| 4 | Tests and CI green | ✅ 14 tests |
| 5 | A reviewer can re-run everything from the README | ✅ |

## Key assumption, stated up front

Discount depth and gross margin are **not in the dataset**. Every money metric is conditional on
them. The deliverable reports a 20-cell sensitivity grid and a verdict at an explicit reference
assumption (20% discount, 30% margin) rather than one number.
