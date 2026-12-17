# Business case — Payback

## The decision this changes

Approving a promotion on in-period sales uplift. In this dataset that test says **yes to 99.7%
of promotions**. It is not a gate; it is a rubber stamp.

## What v1 shows (run of record, 1,115 stores, 942 days, 77,580 promotion events)

| Finding | Value |
|---|---|
| Median in-promo uplift | +40.4% (IQR 28.9% to 53.6%) |
| Sales rose during the promotion | 99.7% of events |
| Median post-promo effect | +0.4% — no pull-forward dip found |
| Paid back at 20% discount / 30% margin | 7 of 64,743 (0.01%) |
| Median break-even margin at 20% discount | 69.0% |
| Median largest defensible discount at 30% margin | 8.7% |
| Promotions that never pay back on any of 20 assumption cells | 55.8% |
| Baseline error on ordinary days (placebo) | MAPE 8.6% |

## The arithmetic that drives it

At list margin `m`, a discount `d` and a volume uplift `u`, the promotion pays back when:

```
m >= d * (1 + u) / u
```

**Worked example.** 30% margin, 20% discount, 40% observed uplift:
the break-even margin is `0.20 * 1.40 / 0.40 = 70%`. The promotion needed 70% gross margin to
break even on the promoted units, against an assumed 30%. It did not pay for itself.

Put the other way round: at a 30% margin, the observed uplift supports a **median average
discount of 8.7%**. Deeper discounts need something the data cannot see — basket growth, traffic,
halo, supplier funding.

## What it costs

| Item | Cost |
|---|---|
| Software | $0 (Python, pandas, Streamlit) |
| Data | $0 (public Rossmann Store Sales, ~38 MB) |
| Compute | ~35 seconds on a laptop CPU, no GPU |
| Maintenance | None in v1; a static dataset and a frozen run |

## Alternatives considered

| Option | Why not |
|---|---|
| Naive in-period uplift | Says yes to 99.7% of promos — no decision value |
| Full causal experiment (A/B by store) | Not available in observational data; needs a retailer's cooperation |
| ML forecasting model | Adds variance and hides the arithmetic; the answer is structural, not predictive |
| **Baseline + break-even rule (chosen)** | Transparent, fast, testable, and shows its assumptions |

## What would make it a business, not a portfolio project

A retailer with promotion and margin data can answer the questions this dataset cannot:
actual discount depth, actual gross margin, basket composition, and traffic. With those three
columns the same rule turns into an approval gate in a promotion workflow. That is the next
investment decision, and it is not one this public dataset can settle.
