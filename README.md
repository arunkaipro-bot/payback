# payback — did the retail promotion pay for itself?

> A promotion lifts sales. That is not the same as paying for itself.

A small, reproducible decision-support tool over real store-day retail data (Rossmann, 1,017,209
store-days, 1,115 stores, 2013–2015). For every promotion week it:

1. builds a **counterfactual baseline** — what sales would have been without the promotion;
2. measures the **in-promo uplift**;
3. checks the 7 days after for a **pull-forward dip**;
4. solves the **break-even** — the gross margin the promotion needed, or the largest discount it
   could support at a given margin;
5. returns a **verdict**, plus the full assumption grid because discount and margin are not in the
   data.

No ML model. No cloud. No private data. Python + pandas, runs in about 35 seconds.

## Results — run of record v1

| Metric | Value |
|---|---|
| Store-day rows | 1,017,209 · 1,115 stores · 942 days (2013-01-01 to 2015-07-31) |
| Promotion events (≥2 day runs) | 77,580 |
| Events with a measurable uplift | 77,425 |
| Events with a clean post-promo window | 64,743 |
| Median in-promo uplift vs baseline | **+40.4%** (IQR 28.9% to 53.6%) |
| Sales rose during the promotion | **99.7%** of events |
| Median post-promo effect (7 days) | **+0.4%** — 47.4% of events show any dip |
| Median net effect (promo + post window) | **+40.6%**, positive in 99.1% |
| Paid back at 20% discount / 30% margin | **7 of 64,743** (0.01%) |
| Break-even gross margin at 20% discount | **69.0%** median |
| Largest defensible discount at 30% margin | **8.7%** median |
| Never pays back on any of 20 assumption cells | **55.8%** of events |
| Baseline error on non-promo days (placebo, n=5,000) | **MAPE 8.6%** |

### What actually happened here

**The post-promo dip did not show up.** I built for pull-forward — customers buying next week's
stock today — and the data does not support it: median post-promo effect is +0.4%, with 47.4% of
events showing any dip at all. That hypothesis is reported as not supported, not quietly dropped.

**The uplift is large and still nowhere near enough.** Sales during a promotion run ~40% above
baseline — a real, clean, well-above-noise effect (baseline error is 8.6%). But the arithmetic is
brutal: at a 30% gross margin, a 20% discount needs a **200%** sales lift just to break even on
the promoted units. The observed +40% supports a median average discount of only **8.7%**.

**Sensitivity — share of events that pay back:**

| Discount | Margin 20% | Margin 25% | Margin 30% | Margin 35% |
|---|---|---|---|---|
| 10% | 1.7% | 9.8% | 25.0% | 44.2% |
| 15% | 0.0% | 0.1% | 2.6% | 7.8% |
| 20% | 0.0% | 0.0% | 0.0% | 0.4% |
| 25% | 0.0% | 0.0% | 0.0% | 0.0% |
| 30% | 0.0% | 0.0% | 0.0% | 0.0% |

## The baseline is the product

`src/payback/baseline.py` is where the honesty lives:

```
baseline(store, day-of-week, date)
    = median Sales on non-promo, open, non-holiday, positive days
      in the same store and same day of week, within +/- 28 days
```

- **Median, not mean** — retail sales have fat right tails.
- **Same day of week** — promotions never run at weekends in this dataset; a pooled average would
  invent uplift out of day-of-week mix.
- **Widens once** to ±56 days if fewer than 3 candidates exist; otherwise `insufficient_data`,
  never a guess.

**Placebo check.** The same baseline applied to 5,000 ordinary non-promo days is off by a median
of 5.2% (MAPE 8.6%, p90 19.5%) with a +1.7% bias (it slightly under-predicts on non-promo days,
so measured uplift is if anything slightly generous). Any uplift smaller than 8.6% is noise.

## Limitations — read before quoting a number

- **Discount depth is not in the data.** Every money figure is conditional on the discount you
  assume. The sensitivity grid exists because a single verdict would be false precision.
- **Gross margin is not in the data.** 30% is an assumption, not a measurement.
- **Store-day grain only.** Basket size, traffic, halo effects and cannibalisation are invisible.
  A promotion can be worth running for reasons this tool cannot see.
- **Not causal.** The baseline is a constructed counterfactual, validated by a placebo test — not
  an experiment.
- **Rossmann's `Promo` flag is not a specific campaign.** It records promo participation, not a
  discount depth, so all monetary numbers are model-based.
- **12,837 of 77,580 events are excluded from net figures** because no clean non-promo window
  followed the run.
- The 7-day post window includes the Saturday after a Mon–Fri promo week; that is deliberate and
  stated.

## Run it

```powershell
git clone https://github.com/arunkaipro-bot/payback
cd payback
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python scripts\download_data.py          # fetches train.csv + store.csv, checks SHA-256
pytest -q                                # 14 tests
python evals\run_analysis.py             # ~35 s -> evals/results/
streamlit run app\streamlit_app.py       # one-screen review tool
```

## Repo map

| Path | What it is |
|---|---|
| `src/payback/money.py` | Break-even arithmetic — pure functions, unit tested |
| `src/payback/baseline.py` | Baseline index + placebo validation |
| `src/payback/events.py` | Find contiguous promotion runs |
| `src/payback/analysis.py` | Uplift, dip, net, verdict, assumption grid |
| `evals/run_analysis.py` | The run of record → `evals/results/` |
| `evals/results/summary-v1.md` | Headline results with the misses called out |
| `evals/results/metrics-v1.csv` | Every headline metric, one row each |
| `evals/results/events-v1.csv.gz` | One row per promotion event |
| `evals/results/sensitivity-v1.csv` | Pay-back share by discount × margin |
| `app/streamlit_app.py` | One-screen review tool with the working shown |
| `docs/` | Charter, business case, requirements, RAID, decisions, metrics, case study, launch post |

## Docs

- [`docs/charter.md`](docs/charter.md) — the decision this tool supports
- [`docs/business-case.md`](docs/business-case.md) — what it replaces and what it costs
- [`docs/requirements.md`](docs/requirements.md) — 9 functional, 5 non-functional
- [`docs/raid.md`](docs/raid.md) — risks, assumptions, issues, dependencies
- [`docs/decisions.md`](docs/decisions.md) — ten decisions, including two reversals
- [`docs/metrics.md`](docs/metrics.md) — eight metrics with actuals
- [`docs/case-study.md`](docs/case-study.md) — one page for a hiring manager
- [`docs/linkedin-post.md`](docs/linkedin-post.md) — launch post with claim check

## Status

| Area | State |
|---|---|
| Data + baseline + analysis | ✅ |
| Tests (14) + CI | ✅ |
| Evaluation run v1 + published metrics | ✅ |
| One-screen app | ✅ |
| Docs + case study + launch post | ✅ |
| Carousel | ⬜ optional |

Built as a portfolio project for AI Program / Project / Product Manager roles, by
[Arun Kumar Sadasivan Pillai](https://linkedin.com/in/akpill).
