# AutomationBench / AutomationBench-AA: notes

Read on 2026-12-22. Every figure belongs to a version; do not mix them.

## Sources
- Artificial Analysis page (v1.5): https://artificialanalysis.ai/evaluations/automationbench-aa
- Paper (v1, April 2026): https://arxiv.org/abs/2604.18934
- Code and public tasks (tag 1.5.0.1, MIT): https://github.com/zapier/AutomationBench

## What it is
Office chores across simulated SaaS apps (47 apps, 767 endpoints in the schema files; the paper says about 500 for v1).
The agent gets `api_search`, `api_fetch`, `base64_encode`, `get_current_time` and at most 50 turns. Code checks the final app state. No LLM judge.

## Scoring
| | One run | Headline |
|---|---|---|
| AA v1.5 | 0 if any guardrail broke, else objectives met / objectives | mean over 100 private tasks x 3 runs |
| Zapier 1.5 | every check must hold | pass^5: tasks passed in all 5 runs |
| Repo `partial_credit` | objectives met / (objectives + broken guardrails) | training reward |

Guardrail = a check that already holds before the agent acts. Objective = every other check.

## Versions
- v1 paper: 600 public + 600+ private tasks. Best full-pass rate 9.9% (Opus 4.7 max). Failed runs that still claimed success: 72% Opus, 91% Gemini, 84% GPT 5.4. Gemini by toolset: 9.6% API, 12.8% Zapier tools, 14.3% limited tools.
- AA v1.0 (July 2026): 657 tasks once, nearly 12,000 checks, best 48.6%.
- v1.5 (December 2026): 100 private tasks, 30 public examples. Best AA score 91.8% (Claude Opus 5.6 max). Best Zapier pass^5 71%.
- Zapier: about 1% of v1.0 tasks could not be solved as written; the string-check decision model agreed with people on 596 of 597 cases; evaluation awareness showed almost no correlation with score (rho 0.03).

## Leaderboards
`leaderboard.json` holds the 29 AA models shown by default (153 tested) and Zapier's top 10. AA values were read from the rendered chart, because the page text doesn't contain them.
