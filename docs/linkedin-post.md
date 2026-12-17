# LinkedIn post — paste-ready

Everything below is checked against `docs/metrics.md` and `evals/results/`. If a number changes,
change it here too.

**Post when:** the repo link works. No video or carousel required.

---

## The post

> A promotion lifts sales. That is not the same as paying for itself.
>
> I analysed 77,580 retail promotions across 1,115 stores and 942 days of daily sales (Jan 2013 – Jul 2015).
>
> Sales rose during 99.7% of them — a median +40% above a fair baseline. So "sales went up" tells you almost nothing.
>
> Then the question that usually escapes the meeting: after the discount, did it pay for itself?
>
> At a 30% gross margin, the median promotion justified an average discount of just 8.7%. That is all the uplift supports. A 20% discount at a 30% margin needs a 200% sales lift to break even on the promoted units.
>
> At a 20% discount / 30% margin, 7 of 64,743 promotions paid back.
>
> Two things surprised me:
>
> 1. The dip I expected wasn't there. I built for customers pulling purchases forward into the promo week. Post-promo sales were +0.4% — no dip. I published it as not supported rather than quietly dropping it.
>
> 2. The "7 of 64,743" number depends entirely on two assumptions — discount depth and margin — neither of which is in the data. So I demoted it and made the headline the largest defensible discount (8.7%), which is true at every margin.
>
> No ML model, no cloud. Pandas and a 35-second run on a laptop CPU. The baseline it's measured against was tested on 5,000 ordinary days: it is wrong by 8.6%, so any uplift smaller than that is noise.
>
> Everything — code, eval set, and the misses — is here: https://github.com/arunkaipro-bot/payback

## First comment

> Repo: https://github.com/arunkaipro-bot/payback
>
> The break-even rule is one line: at margin m, discount d and uplift u, the promo pays back when m ≥ d(1+u)/u. The sensitivity grid is in evals/results/sensitivity-v1.csv.
>
> Limitations are in the README: discount and margin are assumptions, the data is store-day only (no basket or traffic), and none of it is causal.

## Claim check

| Claim in post | Source |
|---|---|
| 77,580 promotions across 1,115 stores | `metrics-v1.csv` (promo_runs, stores) |
| 99.7% show sales above baseline | `metrics-v1.csv` (share_uplift_positive 0.9966) |
| Median +40% uplift | `metrics-v1.csv` (uplift_median 0.4035) |
| Median largest defensible discount 8.7% at 30% margin | `metrics-v1.csv` (max_discount_median_at_30pct_margin 0.0866) |
| 20% discount at 30% margin needs 200% lift | Formula m = d(1+u)/u → u = d/(m−d) = 0.2/0.1 = 2.0 |
| 7 of 64,743 paid back at 20%/30% | `metrics-v1.csv` (verdict_paid_back 7 / 64,743) |
| Post-promo +0.4%, no dip | `metrics-v1.csv` (dip_median 0.0037) |
| Baseline error 8.6% | `metrics-v1.csv` (placebo_mape 0.0858) |

## Do not say

- "Promotions don't work" — the data only speaks to the *promoted units* and to discount depth
  that was never recorded. Basket, traffic and halo are invisible here.
- "I proved" or "causal" — the baseline is a constructed counterfactual, not an experiment.
- "7 of 64,743" without the assumption attached — always state 20% discount / 30% margin.
