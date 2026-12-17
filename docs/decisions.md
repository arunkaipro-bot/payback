# Decisions — Payback

| ID | Decision | Why | Reversal? |
|---|---|---|---|
| D-01 | Unit of analysis = a contiguous store promotion run (≥2 days) | 99.99% of runs are Mon–Fri 5-day weeks; clean interpretable unit | — |
| D-02 | Baseline = median of same-store, same-weekday, non-promo, open, non-holiday, positive days within ±28 days | Day-of-week structure is huge and promos never run weekends; median resists outliers | — |
| D-03 | Widen the window once to ±56 days if fewer than 3 candidates; else `insufficient_data` | Avoid guessing; only 155 events lost | — |
| D-04 | Post-promo window = 7 calendar days after the run, excluding promo, closed, holiday days; require ≥3 usable days | Short enough to avoid seasonality drift; long enough to detect pull-forward | — |
| D-05 | Verdict is conditional on stated discount and margin; never presented as measured | Neither exists in the data | — |
| D-06 | Report a 20-cell sensitivity grid alongside the reference verdict | A single verdict would be false precision | — |
| D-07 | **Changed:** find runs on the promo flag alone, not promo∧open | First implementation split a 3-day run into two 1-day runs when the middle day was closed | ✅ reversed after test |
| D-08 | **Changed:** expected a post-promo dip; it is not in the data | Median post-promo effect +0.4%, 47.4% negative. Reporting the null honestly | ✅ hypothesis not supported |
| D-09 | No ML model in v1 | The answer is structural (arithmetic of discount vs margin), not predictive | — |
| D-10 | Download data from Hugging Face mirror with pinned SHA-256 rather than requiring a Kaggle account | Reproducible with no credentials; checksum catches a changed mirror | — |
| D-11 | Headline metric = median largest defensible discount at 30% margin (8.7%), not the 20%/30% verdict count | The verdict count depends entirely on an arbitrary assumption; the discount support is the usable number | — |
| D-12 | 20% discount / 30% margin fixed as the reference assumption | Plausible mid-point for the sector; stated everywhere it is used | — |

## D-11 in one line

"7 of 64,743 paid back" is true only at 20%/30%. "At a 30% margin the median promotion supports
an 8.7% discount" is true at every assumption and is the number a manager can act on.
