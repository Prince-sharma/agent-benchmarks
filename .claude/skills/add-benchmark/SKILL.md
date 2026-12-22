---
name: add-benchmark
description: Add a new agent benchmark to this folder, end to end. Research it, run it with Sarvam-hosted models, validate the grader, build the light-mode explorer page and narrated video, and write the docs. Use when the user gives a benchmark link or name and asks to add, run, explain or deep-dive it.
---

# Add a benchmark

Read `AGENTS.md` first: it has the deliverables, API details, sandbox rules and gotchas. This file is the order of work and what must be true before moving on.

**Template to copy: `automationbench/`** (newest and cleanest). For a Docker or Harbor benchmark, take the run scripts from `revenuebench/`; for MCP worlds, from `apex-agents/`.

## 1. Research
- Read the leaderboard page, the paper, the repo README and the grader source code. Prefer the code when they disagree.
- Write down: who made it, version, number of tasks, public or private, tools, turn limit, how one run is scored, what the headline number means, known criticisms.
- Save sources, version and date read in `<bench>/notes/`, and the leaderboard as JSON.
- **Done when** you can explain in two sentences what a zero means and what a full score means.

## 2. Set up and validate
- Clone at a fixed tag into `<bench>/<Upstream>/`. Don't edit upstream code. Use its env hooks, or wrap it.
- Run the grader three ways: do nothing, reference solution, reference plus one harmful action.
- Smoke-test one task per model. Look at the transcript, not only the score.
- **Done when** all three grader checks give the expected score.

## 3. Run
- Write `run.sh <model> [repeat] [tasks]` with an explicit output limit. Run models in parallel in the background.
- Estimate the cost from the smoke test first. Ask the user before spending far more than earlier benchmarks did (about ₹1,000 in all for AutomationBench).
- **Done when** every task has a result, and you have checked for `length` stops, errors and aborted tasks. Investigate outliers, and report re-runs next to the original instead of replacing it.

## 4. Explorer (`viewer/`, next free port in AGENTS.md)
- Copy `automationbench/viewer/{serve.py,assemble.py,src/}`. Rewrite `build.py` for the new format, keeping the shape: `index.json`, `tasks/<id>.json`, `runs/<id>.json`.
- `src/explainer.html` sections: TL;DR, comparison with earlier benchmarks, anatomy of a task, environment, tools with real output, one worked example, scoring (interactive if possible), inside the grader, traps with links, lifecycle, leaderboard, our results, findings, setup differences, limits, glossary. Each starts with an "In plain English" box.
- Turn machine checks into plain sentences.
- Findings: name the run, quote the transcript, link to the turn. State only what the transcript shows.
- Add the server to `.claude/launch.json`.
- **Done when** `tools/check_pages.py` (adapt the page list) reports no problems and you have looked at the screenshots.

## 5. Video (`video/`)
- Copy the files from `automationbench/video/`: `scenes_explainer.py` (slides), `walkthroughs.json` (replays, written by hand), `outro.json` (results and takeaways).
- Pick 3 or 4 replays that contrast: one clean success, one honest failure, one surprising failure.
- Render with scene ids first, check frames, then render everything.
- **Done when** every number spoken matches `index.json`, and the final file has both sound and picture for its full length.

## 6. Docs
- `<bench>/README.md`: results, layout, commands, differences from the official setup.
- `AGENTS.md`: a table row, the next free port, and any new lesson that would have saved time. Correct outdated facts instead of adding a second version.
- Update this skill if a step was wrong or missing.

## 7. Website
- Read the benchmark's licence and README for limits on publishing tasks, rubrics or transcripts. Then follow step 6 of `CONTRIBUTING.md`.
- Ask the user before pushing: it goes live on a public site.
- **Done when** `site/build.py` says "checks passed" and `site/check_pages.py` reports no problems.

## 8. Report to the user
Lead with the results table and the most surprising finding. State what isn't comparable, what was run only once, and anything not verified.
