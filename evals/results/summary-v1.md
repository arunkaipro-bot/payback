# Payback — evaluation summary v1

Run: 2026-12-16 19:26 | stores: 1,115 | days: 942 | 2013-01-01 to 2015-07-31

Events: 77,580 promo runs (>=2 days). With measurable uplift: 77,425. With a clean post-promo window: 64,743. With net measurable: 64,743.


## Headline

- Median in-promo uplift vs baseline: **40.4%** (IQR 28.9% to 53.6%).
- Share of events where sales rose in the promo: **99.7%**.
- Median post-promo dip (measurable events): **0.4%**; 47.4% of events show a dip.
- Median net effect (promo + post window): **40.6%**; 99.1% positive.
- At 20% discount / 30% margin: **7 of 64,743** paid back (0.0%); 64,627 did not.
- **Naive false positives**: of 64,573 events where in-promo sales rose, 64,566 (**100.0%**) did not pay back.
- Median break-even gross margin at 20% discount: **69.0%**.
- Median maximum defensible discount at 30% margin: **8.7%**.
- Mean share of the 20-cell assumption grid on which an event pays back: **4.6%**; 55.8% of events never pay back on any cell.

## Baseline honesty check (placebo)

The same baseline applied to 5,000 ordinary non-promo days: MAPE **8.6%**, median abs error 5.2%, p90 19.5%, bias 1.7%. Any measured uplift smaller than this is indistinguishable from baseline noise.


## Sensitivity — share of events that pay back

| Discount | Margin 20% | Margin 25% | Margin 30% | Margin 35% |
|---|---|---|---|---|
| 10% | 1.7% | 9.8% | 25.0% | 44.2% |
| 15% | 0.0% | 0.1% | 2.6% | 7.8% |
| 20% | 0.0% | 0.0% | 0.0% | 0.4% |
| 25% | 0.0% | 0.0% | 0.0% | 0.0% |
| 30% | 0.0% | 0.0% | 0.0% | 0.0% |



## What this does not know

- Discount depth: not present in the data. All money figures are conditional on the stated discount.
- Gross margin: not present in the data. 30% is an assumption, not a measurement.
- Basket size, halo, traffic effects: not observable in store-day sales.
- Events without a clean post-promo window are excluded from net figures (12,837 of 77,580).
