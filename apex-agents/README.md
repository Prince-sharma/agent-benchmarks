# APEX-Agents — local setup, trajectory explorer, explainer video

**On the website:** [overview, video and explorer](https://prince-sharma.github.io/agent-benchmarks/apex-agents/). The upstream code isn't in this repository: run `./setup.sh apex-agents` from the top folder first. Raw run folders aren't included either, so paths to them below refer to files you create by running the benchmark.

Paper: [APEX-Agents (arXiv 2601.14242)](https://arxiv.org/abs/2601.14242) · Data: [mercor/apex-agents](https://huggingface.co/datasets/mercor/apex-agents) (gated, needs `hf auth login`) · Harness: [Archipelago](https://github.com/Mercor-Intelligence/archipelago)

Paper notes: [notes/paper_summary.md](notes/paper_summary.md)

## Layout

| Path | What |
|---|---|
| `archipelago/` | Upstream harness (environment container + agent runner + grader). `agents/.env` and `grading/.env` point LiteLLM's `openai/` provider at Sarvam (`https://api.sarvam.ai/v2`). |
| `run.sh`, `run_task.py` | Run one task end-to-end with a Sarvam model: fresh container → world snapshot → all MCP apps → ReAct toolbelt agent → snapshot → LLM-judge grading. |
| `run_samples.sh` | The 3 sample runs (#368 Law/GLM 5.3, #16 IB/Sarvam-105B, #229 IB/DeepSeek V4.1 Flash). |
| `runs/<task>__<model>/` | Per-run output: `trajectory.json`, `grades.json`, snapshots, meta. |
| `viewer/` | Trajectory explorer: Worlds → Tasks → Runs → step-by-step trajectory. |
| `video/` | Explainer video generator (slides + viewer captures + Sarvam Bulbul TTS narration). |

## Run a task

```bash
./run.sh 368                          # task index 0-479, default model glm5.3
./run.sh 16 sarvam-105b
./run.sh 229 deepseekv4.1-flash-1017 --judge glm5.3 --max-steps 50
```

Models with tool calling on the Sarvam API: `glm5.3`, `glm5.3-flash`, `sarvam-105b`, `deepseekv4.1-flash-1017`, `gemma4`, `qwen38-27b` (plus provisioned `kimi-k3.1-pro`, `deepseekv4-pro`, …; `GET /v2/models`).

Needs Docker Desktop running, with ~15 GB free disk for the environment image (it bundles LibreOffice and Chromium for the docs/slides apps).

Differences from the paper:
- Models are served by Sarvam rather than the original providers. The judge is GLM 5.3, not Gemini 3 Flash.
- `max_steps` defaults to 50 here, vs. 250 in the paper. One run per task, not 8.
- **The code-execution sandbox has internet access locally** (the paper ran with web access off). In the #16 run, Sarvam-105B fetched a 10-K from sec.gov through a proxy. Block container egress if you need strict parity.
- GLM 5.3 as judge can be unstable on borderline answers. Re-grading #229 gave fail/pass/fail, and its rationales come back truncated. The viewer shows any `grades_regrade*.json` as a stability check.

## Sample runs

| Task | Model | Result |
|---|---|---|
| #368 Law: is the cancelling date 180 days? | GLM 5.3 | pass (1.0), 11 steps, 73 s |
| #16 IB: KVUE P/E ratio | Sarvam-105B | fail: hit the 50-step cap; never opened the world's DCF model, chased EDGAR and the web instead |
| #229 IB: ATR vs peer 2024 performance | DeepSeek V4.1 Flash | 0.0: computed the gold 28.61% but led with the cumulative 36.40%; the judge split on re-grades |

## Explore trajectories

```bash
cd archipelago/agents && uv run python ../../viewer/build.py   # refresh viewer/data after new runs
python3 ../../viewer/serve.py 8765                               # open http://localhost:8765
```

All 33 worlds and 480 tasks (prompt, rubric, gold answer) are browsable. Tasks with runs show coloured score badges. Open a run for the stats, the trajectory map (one block per model turn, coloured by app), and a step player (← → keys) showing reasoning, visible message, tool calls with args, tool results, the final answer, and the judge's verdict per criterion.

## Make the video

```bash
cd archipelago/agents && uv run python ../../video/gen_traj_scenes.py <run_id> ...   # LLM-drafted narration → video/scenes_traj.json (review/edit it)
cd ../grading && uv run python ../../video/make_video.py                             # → video/apex_agents_explainer.mp4
```
The viewer server must be running on :8765. Narration uses Sarvam `bulbul:v3` (speaker `shubh`).
