# AGENTS.md: playbook for benchmark deep-dives in this folder

Each subfolder is one agent benchmark we cloned, ran with Sarvam-hosted models, and explained:

| Folder | Benchmark | Harness | Viewer port |
|---|---|---|---|
| `apex-agents/` | APEX-Agents (Mercor), professional-services worlds | Archipelago (MCP apps + ReAct toolbelt) | 8765 |
| `revenuebench/` | RevenueBench (Snorkel AI + Rox), B2B sales work | Harbor 0.27 + `terminus-2` | 8766 |
| `automationbench/` | AutomationBench-AA (Zapier, scored by Artificial Analysis), cross-app office chores | Zapier's own Python harness, no Docker | 8767 |
| `apex-agents-pro/` | APEX-Agents-Pro (Mercor), professional work where the request itself is often wrong | Harbor 0.27 + Mercor's ReAct Toolbelt | 8768 |

**Adding a new benchmark? Use the `add-benchmark` skill** (`.claude/skills/add-benchmark/SKILL.md`): the step-by-step procedure with checks. This file holds what the user wants and the facts and gotchas. Next free port: 8769.

Read the folder's `README.md` before changing anything in it.

## What the user wants for each new benchmark (the deliverable)

1. **Clone and actually run it** locally with Sarvam-hosted models (GLM and DeepSeek, or bigger ones if they're enabled). Run one task per task family/type, with each model. If a full pass is cheap (AutomationBench: ₹33 to ₹730 per model), run every public task.
2. **A local explorer page** (`<bench>/viewer/`, static `index.html` + `build.py` → `data/index.json` + `data/runs/*.json`, `serve.py`):
   - A **"How it works" explainer**: plain-English "In plain English" callouts first, then deep-dive details (mechanics, grading internals, anti-gaming rules, lifecycle, our setup and how it differs from the official one, glossary). Crystal-clear, but goes all the way into the details.
   - Every task browsable (prompt, inputs, rubric).
   - Run replay: stats, a coloured trajectory map (one block per turn), a step player (← → keys) with reasoning, commands/tool calls, outputs, deliverables, and per-criterion grading verdicts. Side-by-side model comparison.
   - **Light mode only** (no dark-mode CSS; `<meta name="color-scheme" content="light">`).
3. **A narrated explainer video** (`<bench>/video/`): HTML slides with `data-step` reveals + screenshots of the viewer in `?focus=1` mode, narrated with Sarvam TTS `bulbul:v3` (speaker `shubh`, pace 1.05), stitched with ffmpeg. Replay narration comes from real step data and is checked against the transcript (see Video pipeline).
4. A `README.md` in the folder: layout, how to run, **differences from the official setup**, how to rebuild viewer and video. Keep `notes/` with the paper/site summary and leaderboard.

## Website and GitHub

- Public repo `Prince-sharma/agent-benchmarks` (the user's **personal** account), site https://prince-sharma.github.io/agent-benchmarks/. Pages serves `docs/` on `main`. `docs/` is built: edit `site/`, then `python3 site/build.py`.
- One `site/benchmarks/<bench>.toml` per benchmark fills the landing page and its overview page. Steps are in `CONTRIBUTING.md`.
- **Before publishing a benchmark, read its licence and README for limits.** RevBench asks for no rubrics or solutions. APEX asks for no scraping. `site/build.py` removes these and its `check()` fails the build if any come back. Never commit `*/viewer/data/`, raw runs, or `revenuebench/video/scenes_traj.json`.
- The public RevenueBench video comes from `revenuebench/video/public_cut.py`, which drops the grading close-ups.
- The landing page walks through one APEX-Agents-Pro run (`EXAMPLE` and `MOMENTS` in `site/build.py`; the build stops if a quote or fact no longer matches). Its GIF is recorded from the built explorer by `site/tour.py`. After changing that explorer: build, serve `docs/` on 8770, record, build again.
- Every APEX-Agents-Pro task has its own page, `docs/apex-agents-pro/tasks/<id>/`, written by `site/tasks.py` from the explorer's data. The landing page leads with one task walked through in detail, one main button per step and plain links for the rest. The other benchmarks' tasks still open in their explorers.
- Copy on the site: say the obvious thing plainly. "Task", "world", "the model", "marked". No insider words without a line that explains them.
- Check pages: serve `docs/` on 8770, then `site/check_pages.py <out> <url> <width> <part/parts>`, several parts at once. The desktop app's preview can't start servers in this folder (macOS privacy), so start them from a shell and attach by URL.

## Sarvam API (models, judge, TTS)

- Key: `.env` → `sarvam_token_factory=…`, and a second one in `sarvam_token_factory_backup` (never print them). On HTTP 402, use the backup (`env_keys()` in `apex-agents-pro/video/make_video.py`). OpenAI-compatible base: `https://api.sarvam.ai/v2` (`/chat/completions`, `/responses`; no Anthropic `/messages`). Auth header: `Authorization: Bearer <key>`. TTS: `POST https://api.sarvam.ai/text-to-speech` with `api-subscription-key`.
- Prices per model (INR per 1M input / cached / output tokens) are in `GET /v2/models`; use them to report cost per task.
- Usable on this key (checked 2026-12-24): `deepseekv4.1-flash-1214` (newest DeepSeek snapshot), `glm5.3`, `glm5.3-flash`, `deepseekv4.1-flash-1017`, `sarvam-105b`, `gemma4`, `qwen38-27b`. **Not enabled** (provisioned throughput): `deepseekv4-pro`, `kimi-k3.1-pro`, `mimo-v2.6-pro`. `kimi-k3` is retired (404). Re-check with `GET /v2/models` plus a 1-token call.
- **Gotcha: default output cap is 2,048 tokens, reasoning included**, on both `/chat/completions` and `/responses`. Always set `max_tokens` / `max_output_tokens` (e.g. 32768). Symptoms: agent turns "hit max_tokens limit", judge JSON truncated (`JSONDecodeError`), so every judged item fails and the score collapses. Graders sized for GPT judges (e.g. 6,000 tokens) are too small for GLM's reasoning.
- **32,768 isn't always enough.** DeepSeek spent a whole turn thinking, hit the limit and scored 0 on a task it solves with 100,000. After every batch, count replies whose stop reason is `length` and re-run those tasks with a higher limit before blaming the model.
- **Default reasoning effort differs by model:** `sarvam-105b` defaults to `low`, `glm5.3` to `max`. Say which was used. For `sarvam-105b`, asking for `high` is accepted but barely changes output length (tested 2026-12-22). After changing any setting, compare output tokens before crediting it with a result.
- Judge substitution: use the benchmark's own env hooks (`JUDGE_BASE_URL`, `JUDGE_MODEL(S)`, `JUDGE_API_KEY`) rather than editing graders. If a grader doesn't set a token limit, put `revenuebench/tools/judge_proxy.py` in front (it only raises the limit). GLM judging its own runs is a caveat. Say so on the page.
- **Validate the judge path before real runs**: run Harbor's `oracle` agent (reference solution) on one task per grader style. It should score ~1.0. Then sanity-check the first graded run: look at the judge's evidence and errors, not just the reward.

## Docker / sandboxing on this Mac

- Docker Desktop's VM kernel lacks `CONFIG_NFT_FIB_INET`, so **Harbor network allowlists fail** ("network_mode='allowlist' is not supported"). Use **Colima** (installed): `colima start --vm-type vz --cpu 6 --memory 8 --disk 40`, then `DOCKER_CONTEXT=colima`. Don't weaken a benchmark's network sandbox; the user chose Colima over that.
- Harbor's egress sidecar (gost) **cuts plain-HTTP requests that get no response bytes for 15 s**. HTTPS tunnels are fine. A host-side proxy must send headers immediately and keep the connection alive (see `revenuebench/tools/judge_proxy.py`).
- From Colima containers the Mac host is `host.lima.internal` (192.168.5.2), which reaches services bound to `127.0.0.1` on the Mac. Add it to the verifier allowlist if a grader must reach a host-side proxy.
- Check free disk first (`df -h`; it has been as low as 20 GB, and was 210 GB on 2026-12-22). Clean up large images/snapshots when done.

## Lessons that apply to any benchmark

- **Validate the grader three ways:** do nothing (expect about 0), a reference solution (expect about 1), and the reference plus one harmful action (expect the penalty). See `automationbench/tools/validate_grader.py`.
- **Recompute the official score yourself** when the harness reports a different number, then check your version against the harness's own number on every run (`automationbench/viewer/build.py` prints `PROBLEMS`).
- **Leaderboard versus what you can run:** check whether the public tasks are the scored ones. If not, say so next to every result. Never mix figures from different benchmark versions.
- Leaderboard numbers are often drawn by JavaScript and missing from fetched text. Open the page in the built-in browser and read them from the rendered chart.
- **A very low or very high score is a question, not a finding.** Check for cut-off replies, context overflow, malformed tool calls and default effort before writing it up.
- Read the reasoning of zero-score runs. The best explanations come from there: GLM noticed a legal hold, then overrode it because it guessed how the test was built.
- Before publishing a finding, look up every detail in the data again (which channel, which amount, which turn). Two confident errors on AutomationBench were caught only that way.
- Re-check each trap's right answer against the grader's checks, not only the emails. A later message in another app can change it.
- macOS has no `timeout` command.
- **Count errors per tool after the first runs.** On APEX every mail call failed, for every model, and it looked like model weakness until the errors were grouped by tool. If one tool never succeeds, suspect the harness.
- **Test image input per model.** GLM 5.3 takes text only on this API and crashes a run when a tool returns an image. Put a relay in front (`apex-agents/tools/text_only_proxy.py`).
- **Looping isn't the same as running out of room.** Before re-running a cut-off reply with a higher limit, count unique sentences. A reply that repeats the same few hundred sentences won't be helped by more tokens.
- **Count repeated steps before you call a run hard-working.** DeepSeek spent about 150 of 199 steps re-reading one tool's manual. A 50-step cap would have hidden why.
- Put a timeout and retries around judge calls. One hung call can hold a lane for an hour.
- When you rerun runs hit by a setup fault, rerun the ones that passed too, and keep the first attempts.

- **One run of every task beats two models on a few**, when the user wants to see the worlds. Order the queue so each field and each world comes up early, then fill in the rest.
- **Browse by world, not by task.** Tasks at one company share nearly all their files, so give each company one page: requests on one side, files by department on the other, and highlight a request's evidence when it is picked (`apex-agents-pro/viewer/worlds.py`, `src/world.js`). Tell the reader when a task has its own version of a file.
- Upstream repos may keep the real files in Git LFS. A 130-byte "PDF" is a pointer: `git lfs pull` before the first run.
- Office files need LibreOffice to become page images. It isn't on this Mac; use the copy inside a benchmark's own Docker image (`apex-agents-pro/viewer/convert.py`). Cache by content hash, since worlds share files.
- Containers that need an API key can go through a small relay on the Mac (`apex-agents-pro/tools/relay.py`): it adds the key, sets output limits, maps the judge's model name and logs tokens per run.
- **Count the judge in the cost estimate, and stop on HTTP 402.** With 12 to 59 checks per task the judge cost as much as the agent, and the account ran out of credits mid-batch. Some of those runs were saved as a score of 0. `apex-agents-pro/run_all.sh` now stops the queue and sets such runs aside.
- Docker Desktop has 7.75 GB here. `apex-agents-pro/run_all.sh` checks memory in use before starting another run; copy that instead of guessing a lane count.

## Harbor tips (if the next benchmark uses Harbor)

- Agent for any OpenAI-compatible model: `-a terminus-2 -m openai/<model> --ak api_base=… --ak 'model_info={…}' --ak 'llm_call_kwargs={"max_tokens":32768}' --ak store_all_messages=true`, with `OPENAI_API_KEY` exported.
- `--ve KEY=VALUE` overrides verifier env (including values hard-coded in `task.toml`). `--allow-agent-host` / `--allow-verifier-host` extend allowlists.
- Output: `jobs/<job>/<trial>/agent/trajectory.json` (ATIF: steps with `reasoning_content`, `message`, `tool_calls`, `observation`), `verifier/{grading_report.json,reward.txt}`, `artifacts/`, `result.json` (timings, exceptions).
- Grading needs the live container for stateful tasks, so fix judge problems **before** those runs finish. Stateless (files-only) tasks can be re-graded from artifacts (`revenuebench/tools/regrade_docs.sh`).
- macOS `xargs -I` caps the command at 255 bytes. Use bash loops for job queues. Run long jobs in the background and wait with an `until` loop.

- terminus-2 types keystrokes into tmux. A model that pastes a huge heredoc can wedge the shell and burn the whole timeout (GLM on size-pipeline-coverage). That is a real result; show it, don't hide it.
- When classifying trajectory commands, strip heredoc bodies first (file contents mention words like "inbox" or "ask"). Detect late messages by their "saved to /app/evidence" lines, once per message.
- Narration drafted by an LLM can overclaim (e.g. "the math was correct" when nothing was graded). Read every cached narration against the trajectory before rendering.

## Video pipeline

- Reuse `automationbench/video/make_video.py` (narrates and encodes segments in parallel). It runs inside `apex-agents/archipelago/grading`'s uv env (has `httpx` + `playwright`, uses installed Chrome): `cd apex-agents/archipelago/grading && uv run python ../../../<bench>/video/make_video.py [scene ids…]`. Passing scene ids renders `preview.mp4` for quick checks.
- Scenes: `{"id", "html", "segments":[{"step":k,"say":…}]}` for slides; `{"url", "segments":[{"url", "js", "say"}]}` for viewer captures. Narration should be spoken English: no symbols, numbers spelled naturally.
- Preferred for replays: write the narration by hand from the transcripts in `walkthroughs.json` (see `automationbench/video/`), with a `highlight` quote per turn. It scrolls to and marks the exact sentence, and avoids LLM overclaiming.
- A follow-up video for the same benchmark goes in `<bench>/video/part2/` (see `apex-agents/video/part2/`): it reuses the AutomationBench renderer, and `scenes.py` checks every quote against the transcript. On the site it is `[video2]` in the TOML, with poster `site/posters/<bench>-2.jpg`.
- Check a few frames in `build/frames/` before rendering the whole thing, **and sample frames from the finished mp4 in the middle of every replay**. Two videos shipped with replays stuck on the intro slide: after `set_content`, a URL that differs only in its `#hash` doesn't reload (fixed with `about:blank`).

- No speech credit? `CAPTIONS=1` in `apex-agents-pro/video/make_video.py` puts the same script on screen as timed captions, with no sound. Say so on the page, and render again without it once there is credit. Don't publish a video voiced by macOS `say`: Apple licenses those voices for personal use only.
- Look at the result pages in the video frames, not only at the slides. That is how we caught the explorer listing a company's own files as "handed in" when a run created none.

## Style of the explanation

- Each section: a one-paragraph "In plain English" summary, then the details (tables, numbered mechanics, collapsible deep dives, inline SVG diagrams that use CSS tokens).
- Always include: the comparison with the previous benchmark, the official leaderboard (from the paper/site), our results table, and our deviations from the official setup.
- Ask the user before installing system software or loosening sandboxes.
