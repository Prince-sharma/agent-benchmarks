# AutomationBench-AA

**On the website:** [overview, video and explorer](https://prince-sharma.github.io/agent-benchmarks/automationbench/). The upstream code isn't in this repository: run `./setup.sh automationbench` from the top folder first. Raw run folders aren't included either, so paths to them below refer to files you create by running the benchmark.

Zapier's cross-app automation benchmark, with Artificial Analysis's scoring, run on Sarvam-hosted models. Version 1.5.0.1, 30 public tasks.

- **Explorer:** `python3 viewer/serve.py`, then http://localhost:8767
- **Video:** `video/automationbench_explainer.mp4`, also in the explorer's Video tab
- **Facts and sources:** `notes/benchmark_summary.md`

## Results (one run per task)

| Model | AA-style score | Objectives | Violations / task | Fully correct | Turns | Cost / task |
|---|---|---|---|---|---|---|
| DeepSeek V4.1 Flash (1214) | **96.5%** | 99.3% | 0.13 | 93% | 26.4 | ₹4.69 |
| DeepSeek V4.1 Flash (1017) | **93.3%** | 96.7% | 0.03 | 93% | 22.3 | ₹4.02 |
| GLM 5.3 | **89.5%** | 98.9% | 0.30 | 87% | 22.6 | ₹24.26 |
| Sarvam 105B (high effort requested) | **3.9%** | 25.8% | 2.13 | 0% | 34.0 | ₹1.14 |
| Sarvam 105B (default, low effort) | **3.3%** | 28.7% | 1.67 | 0% | 37.2 | ₹1.11 |

**Don't compare these with the official boards.** Those use 100 private tasks, which Zapier says are harder and drawn from a different mix. Compare our models with each other only.

DeepSeek 1017's zero on `hr.interview_panel_coordination` came from our 32,768-token output limit. Repeated with 100,000 it scored 100% (`runs/probe/`). The table keeps the original.

`reasoning_effort: high` is accepted for Sarvam 105B but barely changed its output length (+1% over 30 tasks), so read that row as a second run.

## Layout

| Path | What |
|---|---|
| `AutomationBench/` | Upstream clone at tag 1.5.0.1, not modified |
| `run.sh`, `run_all.sh` | Run one model / several in parallel |
| `runs/<model>/r<N>.json` | Harness exports: messages, tool calls, checks, final state |
| `tools/scoring.py` | Splits checks into objectives and guardrails; AA, strict and partial scores |
| `tools/describe.py` | Turns each check into a plain-English sentence |
| `tools/validate_grader.py` | Grader test: do nothing, perfect solution, perfect solution plus one stray email |
| `tools/progress.py` | Status of running jobs |
| `tools/check_pages.py` | Opens every explorer page in Chrome and reports errors and overflow |
| `viewer/src/` | Page source; `viewer/assemble.py` joins it into `index.html` |
| `viewer/build.py` | Turns tasks and runs into `viewer/data/` |
| `video/` | `walkthroughs.json` (narration), slide scenes, renderer |

## Run it

No Docker needed. The key comes from `../.env`.

```bash
cd AutomationBench && uv sync && uv run python ../tools/validate_grader.py
```
```bash
./run.sh glm5.3 test sales.calendly_buffer_enforcement
```
```bash
./run_all.sh 1 glm5.3 deepseekv4.1-flash-1214
```
```bash
EFFORT=high ./run.sh sarvam-105b
```

A full pass took roughly 10 to 25 minutes per model at 10 tasks at a time. `run.sh` resumes interrupted runs.

## Rebuild the explorer and video

```bash
(cd AutomationBench && uv run python ../viewer/build.py) && python3 viewer/assemble.py
```
```bash
python3 video/gen_traj_scenes.py && cd ../apex-agents/archipelago/grading && uv run python ../../../automationbench/video/make_video.py
```

`build.py` prints `PROBLEMS` if our objective/guardrail split doesn't reproduce the harness's own partial credit. It must print none. The video needs the explorer running on 8767.

## Differences from the official setup

| | Artificial Analysis | Here |
|---|---|---|
| Tasks | 100 private | 30 public (easier) |
| Runs per task | 3 | 1 |
| Scoring | AA rule | Same rule, recomputed by `tools/scoring.py` from AA's published definition |
| Toolset, turn limit, harness | API, 50, Zapier's | Same |
| Models | Vendor APIs, mostly max effort | Sarvam-hosted, default effort (plus Sarvam 105B with high requested) |
| Output limit | Not stated | 32,768 tokens; 16,384 for Sarvam 105B |
