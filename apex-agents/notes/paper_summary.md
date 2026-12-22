# APEX-Agents (arXiv 2601.14242v3) — working notes

Source: https://arxiv.org/abs/2601.14242 (Mercor, Vidgen et al., v3 Feb 2026). Items marked (?) are unverified.

## What it is
- Long-horizon, cross-application professional tasks: Investment Banking, Management Consulting, Corporate Law.
- 480 tasks / 33 worlds (IB 10, MC 11, Law 12); 160 tasks per domain; 8–20 tasks per world (avg 14.5).
- A **world** = a project scenario built by experts role-playing a team (partner/associate/analyst) for 5–10 days → ~166 files/world plus mail, calendar, chat data.
- 9 apps / 63 tools via MCP: Calendar, Chat, Code Execution, Documents, Filesystem, Mail, PDFs, Spreadsheets, Presentations (+EDGAR & market data in 2 IB worlds). No web search.
- Outputs: 422 console-message tasks, 58 file-output tasks (new/edited sheets, docs, decks).
- Rubrics: 1–10 binary criteria (mean 4.06); ALL must pass for the task to pass. Gold output per task.
- 256 experts (mean 12.9 yrs experience). 20% of tasks re-done by independent experts for QC.

## Harness (Archipelago)
- Environment container (MCP gateway) → ReAct "toolbelt" agent (starts with meta-tools; must add domain tools) → Grader (before/after snapshot + LLM judge).
- 250-step cap; context summarised at 70% of window; agent cannot ask clarifying questions.

## Evaluation
- 8 models × 8 runs × 480 tasks = 30,720 trajectories.
- Judge: Gemini 3 Flash (low thinking), grades each criterion separately, sees output + change log, NOT the trajectory.
- Judge vs humans on 747 items: 98.5% accuracy, precision 96.7%, recall 98.1%.
- Metrics: Pass@1 (all criteria met), Pass@8 (any of 8), Pass^8 (all of 8), Mean score (partial credit).

## Results (Pass@1 / Pass@8 / Pass^8 / Mean)
| Model | Pass@1 | Pass@8 | Pass^8 | Mean | IB | MC | Law |
|---|---|---|---|---|---|---|---|
| Gemini 3 Flash | 24.0 | 36.7 | 13.4 | 39.5 | 26.7 | 19.3 | 25.9 |
| GPT-5.2 | 23.0 | 40.0 | 11.0 | 38.7 | 27.3 | 22.7 | 18.9 |
| Claude Opus 4.5 | 18.4 | 34.0 | 8.8 | 34.8 | 21.6 | 13.2 | 20.2 |
| Gemini 3 Pro | 18.4 | 37.3 | 6.5 | 34.1 | 18.8 | 12.4 | 23.9 |
| GPT-5 | 18.3 | 31.0 | 7.7 | 32.9 | 27.3 | 12.3 | 15.3 |
| Grok 4 | 15.2 | 32.9 | 4.7 | 30.3 | 17.0 | 12.0 | 16.5 |
| GPT-OSS-120B | 4.7 | 11.5 | 1.2 | 14.5 | 2.7 | 3.5 | 7.8 |
| Kimi K2 Thinking | 4.0 | 14.4 | 0.3 | 11.5 | 1.2 | 2.9 | 8.0 |

## Behaviour
- Mean steps/run: Claude 19, Gemini 3 Pro 24, Grok 31, GPT-5 34, GPT-5.2 35, GPT-OSS 43, Gemini 3 Flash 54, Kimi 92.
- Gemini 3 Flash ≈5.3M tokens/run (5× GPT-5.2). Kimi times out 29.8% ("doom loops").
- Every agent scores zero on ≥40% of runs. File-output tasks are 5–7 pts harder.
- Passing runs: ~6 fewer steps, more file listing, less tool inspection → efficient exploration wins.
- Unrequested deletions in 36 trajectories (0.12%), 21 of them GPT-5.2.
- Most-used tools: code exec, toolbelt_add_tool, list files, read spreadsheet tab, search PDF.
