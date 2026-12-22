# RevenueBench: local setup, trajectory explorer, explainer video

**On the website:** [overview, video and explorer](https://prince-sharma.github.io/agent-benchmarks/revenuebench/). The upstream code isn't in this repository: run `./setup.sh revenuebench` from the top folder first. Raw run folders aren't included either, so paths to them below refer to files you create by running the benchmark.

Benchmark: [snorkel-ai/RevBench](https://github.com/snorkel-ai/RevBench) · Site: [revenueagentbench.com](https://revenueagentbench.com/) · Harness: [Harbor](https://github.com/laude-institute/harbor) 0.27.0

Notes from the website (leaderboard, findings): [notes/website_summary.md](notes/website_summary.md)

## Layout

| Path | What |
|---|---|
| `RevBench/` | Upstream repo, unmodified (36 tasks). |
| `run.sh` | Run one task with a Sarvam-hosted model: Harbor `terminus-2` agent → `api.sarvam.ai/v2`; judge = Sarvam model through the graders' `JUDGE_BASE_URL` / `JUDGE_MODEL(S)` hooks. |
| `run_samples.sh` | The 6 sample runs (3 tasks × GLM 5.3 / DeepSeek V4.1 Flash), two lanes in parallel. |
| `revbench_sarvam.yaml` | Harbor job config: install hosts for the agent phase, judge hosts for the verifier. |
| `tools/judge_proxy.py` | Pass-through proxy to Sarvam for the judge: raises the output-token limit and keeps slow responses alive through the sandbox (see below). Must run on `:8790`. |
| `tools/regrade_docs.sh` | Re-grade a finished documents-only trial from its saved `/app/output`. |
| `jobs/<task>__<model>/<trial>/` | Harbor output: `agent/trajectory.json` (ATIF), `verifier/grading_report.json` + `reward.txt`, `artifacts/app/output/`. |
| `viewer/` | Explorer: explainer page, all 36 tasks (brief, evidence, people, late messages, rubric), run replays, model comparison, video. |
| `video/` | Explainer video generator (slides + viewer captures + Sarvam Bulbul TTS). |

## Run

Needs Docker via **Colima** (`brew install colima && colima start --vm-type vz --cpu 6 --memory 8 --disk 40`): Docker Desktop's VM kernel lacks `CONFIG_NFT_FIB_INET`, so Harbor can't enforce the tasks' network allowlists there and rejects every task. `run.sh` sets `DOCKER_CONTEXT=colima`.

```bash
python3 tools/judge_proxy.py &                    # judge pass-through on :8790
./run.sh run-discovery-and-demo glm5.3            # task, agent model, [judge model, default glm5.3]
./run_samples.sh                                  # all 6 sample runs
python3 viewer/build.py && python3 viewer/serve.py   # http://localhost:8766
```

## Differences from the official setup

- **Agent harness:** `terminus-2` (tmux, JSON keystrokes) instead of the leaderboard's harness. One attempt per task, not 3.
- **Judge:** GLM 5.3 instead of GPT-5.5, so GLM grades its own runs. Scores are indicative.
- **Token limits:** Sarvam caps output at 2,048 tokens (reasoning included) when a request sets no limit. The agent gets `llm_call_kwargs={"max_tokens":32768}`. The judge goes through `tools/judge_proxy.py`, which raises the grader's 6,000-token limit (sized for GPT-5.5) to 32,000. Without it, GLM's reasoning used up the budget, the judge's JSON was truncated, and every judged item failed (the first settle-account-ownership runs scored 0.10 this way; re-graded with `tools/regrade_docs.sh` they score 0.67; the original reports are kept as `*.orig`).
- **Sandbox timeout:** inside a task, the verifier's traffic goes through Harbor's egress sidecar (gost). Plain-HTTP requests that get no response bytes for 15 s are cut (`RemoteDisconnected` / `Connection reset`), while HTTPS tunnels are fine. GLM judge calls take 20–90 s, so the proxy sends the 200 headers at once and a space every 4 s until Sarvam answers (leading whitespace is valid JSON). Check: the oracle agent (reference solutions) scores **1.00** on both grader styles with this setup.
- **Events tasks' judge** is hard-coded to `@openai/gpt-5.5` in `task.toml`; `run.sh` overrides it with `--ve JUDGE_MODELS=@openai/glm5.3`, which routes to Sarvam's `/v2/responses`.
- Bigger Sarvam models (DeepSeek V4 Pro, Kimi K3.1 Pro, MiMo Pro) are on provisioned throughput and not enabled for this key.

## Make the video

```bash
python3 viewer/serve.py &                                                        # viewer on :8766
cd ../apex-agents/archipelago/agents && uv run python ../../../revenuebench/video/gen_traj_scenes.py <run_id> ...
cd ../grading && uv run python ../../../revenuebench/video/make_video.py         # → video/revenuebench_explainer.mp4
```
