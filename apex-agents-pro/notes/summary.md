# APEX-Agents-Pro: notes

Read 24 December 2026. Dataset revision `bf0de4575ba21dd0e51eeac45e23d194b9fc9012`.

**A zero** means nothing usable was handed in, or none of the checks were met. **A full score** means every weighted check was met, including the core ones that decide whether the work can be used.

| | |
|---|---|
| Maker | Mercor, launched 17 December 2026 |
| Size | 200 tasks, 100 public (this dataset) and 100 private. 10 professional fields |
| Licence | CC BY 4.0. The card sets no limit on republishing. No reference solutions are included |
| Agent | ReAct Toolbelt from Archipelago (commit `888cfee`), run through a Harbor adapter in the dataset |
| Limits | 1,000 turns, 6 hours |
| Judge | DeepSeek V4.1 Flash through OpenRouter, low effort, one call per check |

## How a run is scored (from the grader code, `tests/`)
- `tests/inputs/banding.json` gives each check a share. Shares add up to 1.
- Score = sum of shares met × a factor for missed **core** checks: 1, 0.75, 0.55, 0.35 for 0, 1, 2, 3 or more.
- "Core" is a list in `banding.json`. It is close to, but not the same as, severity "Critical".
- App-state checks (`ver_*.py`) read the app's records after the run. The rest (`ver_*.toml`) are judged from the output file and the listed source documents.
- A missing or wrongly named output file fails its checks without a judge call.
- If the judge errors, the trial gets no reward rather than a zero.

## Leaderboard
The leaderboard's "rubric score" is stricter: missing any Critical check zeroes the run. `leaderboard.json` holds the figures we show.

mercor.com refuses automated reading (HTTP 403), so those figures are **second-hand**, from Futurum's summary. That page says it was written with AI. A search result also quoted different scores for newer models on Mercor's main page. We could not confirm them, so they are left out.

## Sources
- Dataset and card: https://huggingface.co/datasets/mercor/apex-agents-pro
- Futurum's summary: https://futurumgroup.com/insights/mercors-apex-agents-pro-exposes-a-critical-gap-in-enterprise-ai-agents/
- Leaderboard (not read directly): https://www.mercor.com/apex/apex-agents-pro-leaderboard/
- Methodology (not read directly): https://www.mercor.com/apex/methodology/
- Archipelago: https://github.com/Mercor-Intelligence/archipelago
