# APEX-Agents — local setup, trajectory explorer, explainer video

**On the website:** [overview, video and explorer](https://prince-sharma.github.io/agent-benchmarks/apex-agents/). The upstream code isn't in this repository: run `./setup.sh apex-agents` from the top folder first. Raw run folders aren't included either, so paths to them below refer to files you create by running the benchmark.

Paper: [APEX-Agents (arXiv 2601.14242)](https://arxiv.org/abs/2601.14242) · Data: [mercor/apex-agents](https://huggingface.co/datasets/mercor/apex-agents) (gated, needs `hf auth login`) · Harness: [Archipelago](https://github.com/Mercor-Intelligence/archipelago)

Paper notes: [notes/paper_summary.md](notes/paper_summary.md)

## Layout

| Path | What |
|---|---|
| `archipelago/` | Upstream harness (environment container + agent runner + grader). `agents/.env` and `grading/.env` point LiteLLM's `openai/` provider at Sarvam (`https://api.sarvam.ai/v2`). |
| `run.sh`, `run_task.py` | Run one task end-to-end with a Sarvam model: fresh container → world snapshot → all MCP apps → ReAct toolbelt agent → snapshot → LLM-judge grading. |
| `run_batch.sh` | The ten varied tasks with three models, one container per model. Skips finished runs, so it can be stopped and restarted. |
| `run_samples.sh` | The first 3 sample runs (#368 Law/GLM 5.3, #16 IB/Sarvam-105B, #229 IB/DeepSeek V4.1 Flash). |
| `tools/text_only_proxy.py` | Relay for models that can't take images (GLM 5.3). It swaps each image for a short note. `run_task.py` starts it when needed. |
| `runs/<task>__<model>/` | Per-run output: `trajectory.json`, `grades.json`, snapshots, meta. |
| `viewer/` | Trajectory explorer: Worlds → Tasks → Runs → step-by-step trajectory. `notes.json` holds the hand-written task notes and findings; `deliverables.py` works out which files a run changed. |
| `video/` | Explainer video generator (slides + viewer captures + Sarvam Bulbul TTS narration). `video/part2/` makes the second video. |

## Run a task

```bash
./run.sh 368                          # task index 0-479, default model glm5.3
./run.sh 16 sarvam-105b
./run.sh 229 deepseekv4.1-flash-1214 --judge glm5.3 --max-steps 250 --port 8082   # own container per port, so runs can go in parallel
TASKS="434 66" MODELS="deepseekv4.1-flash-1214" ./run_batch.sh
```

Models with tool calling on the Sarvam API: `glm5.3`, `glm5.3-flash`, `sarvam-105b`, `deepseekv4.1-flash-1214`, `deepseekv4.1-flash-1017`, `gemma4`, `qwen38-27b` (plus provisioned `kimi-k3.1-pro`, `deepseekv4-pro`, …; `GET /v2/models`).

Needs Docker Desktop running, with ~15 GB free disk for the environment image (it bundles LibreOffice and Chromium for the docs/slides apps).

Differences from the paper:
- Models are served by Sarvam rather than the original providers. The judge is GLM 5.3, not Gemini 3 Flash.
- One run per task, not 8. The ten newer tasks allow 250 steps, as in the paper, and 60 minutes. The first three runs stopped at 50 steps.
- Reasoning effort is each model's default on Sarvam's API: `max` for GLM 5.3, `high` for both DeepSeek versions. Up to 100,000 tokens per reply.
- **Mail was broken in all the published runs.** At the harness version we use, the combined `mail` tool rejects every one of its own replies ("Output validation error: None is not of type 'object'"), so no agent can read email. The four runs that tried are marked in the explorer. `run_task.py` now switches the mail server to its separate tools (`list_mails`, `read_mail`, …), which work.
- **GLM 5.3 can't see images.** Two of its runs crashed when a tool returned one, so its image results are replaced with a note. Both runs were repeated.
- **The code-execution sandbox has internet access locally** (the paper ran with web access off). In the #16 run, Sarvam-105B fetched a 10-K from sec.gov through a proxy. Block container egress if you need strict parity.
- GLM 5.3 as judge can be unstable on borderline answers. Re-grading #229 gave fail/pass/fail, and its rationales come back truncated. The viewer shows any `grades_regrade*.json` as a stability check.

## Sample runs

| Task | Model | Result |
|---|---|---|
| #368 Law: is the cancelling date 180 days? | GLM 5.3 | pass (1.0), 11 steps, 73 s |
| #16 IB: KVUE P/E ratio | Sarvam-105B | fail: hit the 50-step cap; never opened the world's DCF model, chased EDGAR and the web instead |
| #229 IB: ATR vs peer 2024 performance | DeepSeek V4.1 Flash | 0.0: computed the gold 28.61% but led with the cumulative 36.40%; the judge split on re-grades |

<!-- results -->
## Results: ten varied tasks, three models

A task passes only if every checklist item is met. One run each, judged by GLM 5.3.

| Task | GLM 5.3 | DeepSeek 1214 | DeepSeek 1017 |
|---|---|---|---|
| #434 Merger maths: who gains per share? | **Pass 8/8** (₹88) | **Pass 8/8** (₹3) | **Pass 8/8** (₹9) |
| #156 What can a buyer afford to pay? | **Pass 6/6** (₹168) | Fail 0/6 (₹27) | Fail 0/6 (₹5) |
| #378 3M's stake, on slides | Fail 4/5 (₹49) | Fail 3/5 (₹3) | Fail 3/5 (₹3) |
| #318 Cost per active hotel member, in an existing deck | **Pass 3/3** (₹55) | **Pass 3/3** (₹3) | **Pass 3/3** (₹5) |
| #418 Do what the manager's email says | Fail 4/10 (₹72) | Fail 4/10 (₹2) | **Pass 10/10** (₹6) |
| #474 Score climate risk by region | Fail 9/10 (₹46) | Fail 9/10 (₹2) | Fail 8/10 (₹4) |
| #177 Rewrite a purchase agreement to protect the buyer | Fail 6/9 (₹290) | Fail 8/9 (₹8) | Fail 7/9 (₹6) |
| #66 Oil spill liability memo | Not run | Fail 7/9 (₹4) | Fail 2/9 (₹5) |
| #354 Who can join the CrowdStrike lawsuit? | Not run | Not run | **Pass 5/5** (₹4) |
| #389 Who owes child support, and how much? | Not run | Not run | Fail 5/10 (₹25) |
| **Tasks passed** | 3 of 7 (₹767) | 2 of 8 (₹52) | 4 of 10 (₹73) |

Not every model ran every task, so the totals can't be compared directly.
<!-- /results -->

## Explore trajectories

```bash
cd archipelago/grading && uv run python ../../viewer/build.py  # refresh viewer/data after new runs
python3 ../../viewer/serve.py 8765                               # open http://localhost:8765
```

All 33 worlds and 480 tasks (prompt, rubric, gold answer) are browsable. Tasks with runs show coloured score badges. Open a run for the stats, the trajectory map (one block per model turn, coloured by app), and a step player (← → keys) showing reasoning, visible message, tool calls with args, tool results, the final answer, and the judge's verdict per criterion.

## Make the video

```bash
cd archipelago/agents && uv run python ../../video/gen_traj_scenes.py <run_id> ...   # LLM-drafted narration → video/scenes_traj.json (review/edit it)
cd ../grading && uv run python ../../video/make_video.py                             # → video/apex_agents_explainer.mp4
```
This video covers the first three runs. Part 2 covers the ten newer tasks:

```bash
cd archipelago/grading && uv run python ../../video/part2/make_video.py             # → video/apex_agents_part2.mp4
```
The viewer server must be running on :8765. Narration uses Sarvam `bulbul:v3` (speaker `shubh`).
