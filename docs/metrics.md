# Metrics — Payback v1

Run of record: 2026-12-16, full dataset, 1,115 stores, 942 days, 77,580 promotion events.
Source: `evals/results/metrics-v1.csv` and `evals/results/summary-v1.md`.

| ID | Metric | Definition | Target | Actual | Verdict |
|---|---|---|---|---|---|
| M-01 | Baseline error (placebo) | MAPE of baseline vs actual on 5,000 ordinary non-promo days | ≤ 10% | **8.6%** | ✅ met |
| M-02 | Median in-promo uplift | (actual − baseline) / baseline on promo days, all measurable events | report only | **+40.4%** (IQR 28.9–53.6%) | reported |
| M-03 | Post-promo effect | Same, over 7 days after the run; negative = pull-forward dip | detect a dip | **+0.4%** median; 47.4% negative | ❌ no dip found |
| M-04 | Paid back at reference | Share of events with verdict `paid_back` at 20% discount / 30% margin | report only | **7 of 64,743 (0.01%)** | reported |
| M-05 | Break-even margin | Gross margin needed at 20% discount, median | report only | **69.0%** | reported |
| M-06 | Largest defensible discount | At 30% margin, median of m·u/(1+u) | report only | **8.7%** | reported |
| M-07 | Naive false-positive rate | Of events where in-promo sales rose, share that did not pay back at reference | report only | **99.99%** (64,566 of 64,573) | reported |
| M-08 | Events with no usable baseline | `insufficient_data` count | < 1% | **155 of 77,580 (0.2%)** | ✅ met |
| M-09 | Events lost to no clean post window | No post-promo measurement | report only | **12,837 (16.6%)** | reported |
| M-10 | Events that never pay back on any assumption cell | `paid_back_share == 0` across 20 discount × margin cells | report only | **55.8%** | reported |
| M-11 | Full evaluation runtime | `evals/run_analysis.py` wall-clock | < 60 s | **~34 s** | ✅ met |

## What the targets hid

Only two metrics had targets, and both were met. The interesting outcomes are the two that were
not designed to pass:

- **M-03 was a hypothesis, and it failed.** The brief assumed pull-forward; the data says there
  isn't one. That is published as `no dip found`, not removed.
- **M-07 looks like a damning number and is mostly an artefact of the reference assumption.**
  At 10% discount / 35% margin the paid-back share rises to 44%. That is why D-11 makes M-06 the
  headline, not M-07.

## Reproduce

```powershell
python scripts\download_data.py
python evals\run_analysis.py
```
