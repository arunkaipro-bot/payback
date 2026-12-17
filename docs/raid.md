# RAID log — Payback

## Risks

| ID | Risk | Likelihood | Impact | Mitigation | Status |
|---|---|---|---|---|---|
| R-01 | Baseline is wrong and every uplift number is wrong with it | Medium | High | Placebo test on 5,000 non-promo days: MAPE 8.6%, p90 19.5%, bias +1.7% | Mitigated, published |
| R-02 | Missing discount/margin makes verdicts look measured | High | High | 20-cell sensitivity grid; verdict labelled with the assumptions; limitations in README, business case and app | Mitigated |
| R-03 | Promotion is worth running for basket/traffic reasons not visible in store-day sales | Medium | Medium | Stated as a limitation on every surface; "not causal" in README | Accepted |
| R-04 | Post-promo window overlaps the next promotion | High | Medium | Promo days excluded from the post window; 12,837 events (16.6%) reported as no clean window | Mitigated |
| R-05 | A reader quotes the 20%/30% verdict as a measured fact | Medium | Medium | Headline is the break-even formula and the 8.7% defensible-discount median; verdicts carry "assumption" in the label | Accepted |
| R-06 | Dataset mirror changes or disappears | Low | Medium | SHA-256 pinned in `scripts/download_data.py`; mirror named | Mitigated |

## Assumptions

| ID | Assumption | If wrong |
|---|---|---|
| A-01 | Discount depth is constant across the promo week and unknown | Verdict shifts along the discount axis of the grid |
| A-02 | Gross margin on list price is in the 20–35% band | Break-even margin is independent of the assumption; only the verdict moves |
| A-03 | The 7 days after a promotion are the relevant pull-forward horizon | Longer window could reveal a later dip; not tested in v1 |
| A-04 | Median over ±28 days is a fair counterfactual | Placebo says error is 8.6% MAPE — any uplift below that is noise |

## Issues

| ID | Issue | Resolution |
|---|---|---|
| I-01 | Original plan assumed a pull-forward dip existed | Data shows median +0.4% post-promo; hypothesis reported as **not supported** |
| I-02 | Rossmann file is not on Kaggle's anonymous endpoint | Fetched from a Hugging Face mirror with pinned SHA-256 |
| I-03 | Promo flag is participation, not a campaign or a discount | Treated as a binary promotion event; money metrics made conditional |
| I-04 | 155 events had too few comparable days for a baseline | `insufficient_data`, never guessed |
| I-05 | Closed day inside a promo could split a run | Runs defined on the promo flag alone; open days counted separately |

## Dependencies

| ID | Dependency | What it affects |
|---|---|---|
| D-01 | Rossmann Store Sales dataset (Kaggle competition, HF mirror) | Everything |
| D-02 | Python 3.12, pandas, numpy, streamlit, pytest | Everything |
| D-03 | Hugging Face mirror availability at clone time | Data download script |
