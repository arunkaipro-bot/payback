# Case study — Payback: did the promotion pay for itself?

## The question

A promotion lifts sales. Every retail promotion does — in the Rossmann data, **99.7% of promotion
weeks** show sales above baseline. So "sales went up" is not a test of anything.

The useful question is whether the promotion **paid for itself after the discount it gave away**.

## What I built

A small, reproducible decision-support tool over 1,017,209 store-days (1,115 stores, 2013–2015):

- a per-store, per-weekday **counterfactual baseline** (median of nearby non-promo days), validated
  against 5,000 ordinary days;
- **uplift**, a **7-day post-promo check** for pull-forward, and the **net effect**;
- the **break-even arithmetic**: at margin m, discount d and uplift u, the promotion pays back when
  m ≥ d·(1+u)/u — so both "what margin did it need" and "what maximum discount did it support";
- a **verdict** plus a 20-cell sensitivity grid, because discount and margin are not in the data.

No ML model. No cloud. ~35 seconds on a CPU, 14 tests, CI green.

## What came out

| Metric | Value |
|---|---|
| Median in-promo uplift | **+40.4%** (IQR 28.9% to 53.6%) |
| Baseline error on ordinary days (placebo) | **MAPE 8.6%** |
| Median post-promo effect | **+0.4%** — no dip found |
| Paid back at 20% discount / 30% margin | **7 of 64,743** |
| Median break-even margin at 20% discount | **69.0%** |
| **Median largest defensible discount at 30% margin** | **8.7%** |
| Events that never pay back on any assumption | **55.8%** |

**The headline:** the observed +40% uplift is real and well above noise — and it still only
supports a median average discount of about **9%** at a normal retail margin. A 20% discount at
a 30% margin needs a **200%** sales lift to break even on the promoted units.

## Two things that did not go to plan

**The dip I expected was not there.** The brief assumed customers pull purchases forward and the
week after a promotion falls. It does not: median post-promo effect is +0.4%, with 47.4% of events
negative. I reported the hypothesis as not supported. I did not drop it from the README.

**The naive verdict was almost useless.** Once I had the arithmetic, the "paid back?" count at
20%/30% was 7 of 64,743 — dramatic, but entirely driven by an assumption I could not observe. I
demoted that number and made the headline **the largest defensible discount** (8.7%), which is
true at every margin. That reversal is D-11 in `docs/decisions.md`.

## What the numbers are careful about

- Discount depth is **not in the data**; every money figure is conditional on it. The sensitivity
  grid is the honest presentation.
- Gross margin is **not in the data**; 30% is an assumption.
- Store-day grain only: basket, traffic and halo effects are invisible, and a promotion can be
  worth running for reasons this tool cannot see.
- **Not causal** — the baseline is a constructed counterfactual with a measured error (8.6% MAPE).
- 12,837 events (16.6%) lacked a clean post-promo window and are excluded from net figures.

## What I would do next with real retailer data

Ask for three columns the public dataset does not have: actual discount depth per promotion, gross
margin, and basket size. With those, this rule becomes an approval gate in a promotion workflow —
and the sensitivity grid collapses to a single factual verdict.

## Links

- Repository: https://github.com/arunkaipro-bot/payback
- Evaluation summary: `evals/results/summary-v1.md`
- Decisions: `docs/decisions.md`
- Launch post: `docs/linkedin-post.md`
