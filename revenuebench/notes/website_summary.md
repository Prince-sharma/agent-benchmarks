# RevenueBench — notes from revenueagentbench.com (fetched 2026-12-04)

Built by Snorkel AI with Rox (revenue expertise / expert review). Version 1 · 36 tasks · updated 2026-12-03.

## Leaderboard (Snorkel post, Table 2 — top 10 of 49 models, 3 runs × 36 tasks = 108 runs/model)
| # | Model | Effort | All-pass rate | Gated score |
|---|---|---|---|---|
| 1 | GPT-6 Astra | max | 30.5% | 0.816 |
| 2 | Opus 5.5 | max | 29.7% | 0.911 |
| 3 | GPT-6.2 Astra | max | 27.8% | 0.870 |
| 4 | Fable 5.2 | max | 25.0% | 0.909 |
| 5 | GPT-6.1 Sol | max | 25.0% | 0.846 |
| 6 | Sonnet 5.5 | max | 24.2% | 0.848 |
| 7 | Gemini 4 Neon | xhigh | 21.3% | 0.905 |
| 8 | GPT-6.2 Sol | max | 17.6% | 0.807 |
| 9 | Fable 5.1 | xhigh | 12.1% | 0.862 |
| 10 | Kimi K3.1 Pro | max | 12.1% | 0.756 |
Completed runs only; timeouts not counted.

- Gated score = weighted rubric score with critical gates applied, averaged over runs. All-pass = share of runs where every rubric item passes.
- No model passes every item in more than 31% of runs; 10 of 49 never do.
- RevOps/SDR hardest: only Gemini 4 Neon passes >6.5% of those runs (17%); 35 of 49 models pass none.
- Same pass rate for GPT-6.1 Sol ($0.71/run) and Fable 5.2 ($15.62/run): spend doesn't buy reliability.
- Key failure: models revise when told exactly what to change, but miss implied revisions when a late message changes a deal.
- Critical gate examples: editing the wrong entity's record, wrong CRM amount/close date, wrong price to a customer, leaked confidential figure.
