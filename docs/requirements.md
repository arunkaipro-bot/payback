# Requirements — Payback v1

## Functional requirements

| ID | Requirement | Status |
|---|---|---|
| FR-01 | Load store-day sales with promotion, open, holiday and day-of-week flags; reject malformed input | ✅ `data.py` |
| FR-02 | Detect contiguous promotion runs per store | ✅ `events.py` |
| FR-03 | Build a baseline for each promo day from same-store, same-weekday, non-promo, open, non-holiday days within ±28 days (median), widening once if fewer than 3 candidates | ✅ `baseline.py` |
| FR-04 | Return `insufficient_data` rather than a guessed baseline when too few candidate days exist | ✅ 155 events |
| FR-05 | Compute in-promo uplift (absolute and %), post-promo effect over the 7 days after, and net effect | ✅ `analysis.py` |
| FR-06 | Compute break-even gross margin and maximum defensible discount for each event | ✅ `money.py` |
| FR-07 | Return a verdict at a stated discount/margin assumption and a 20-cell sensitivity grid | ✅ |
| FR-08 | Validate baseline accuracy on non-promo days (placebo test) and report it | ✅ n=5,000, MAPE 8.6% |
| FR-09 | One-screen UI: pick store and promotion, show verdict, working and assumption grid | ✅ `app/streamlit_app.py` |

## Non-functional requirements

| ID | Requirement | Target | Actual |
|---|---|---|---|
| NFR-01 | Full evaluation runtime on a laptop CPU | < 60 s | ~34 s |
| NFR-02 | No GPU, no API key, no network at analysis time | Required | ✅ |
| NFR-03 | All headline numbers reproducible from committed code and documented data | Required | ✅ `evals/run_analysis.py` |
| NFR-04 | Unit tests for the financial model and the baseline | ≥ 10 | ✅ 14 |
| NFR-05 | If discount/margin are unknown, never present a single verdict as measured | Required | ✅ sensitivity grid + stated reference |

## Explicit non-requirements

- No forecasting model.
- No real-time integration.
- No claim of causal identification.
- No discount or margin data invented to make the numbers look complete.
