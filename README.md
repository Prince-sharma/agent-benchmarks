# Agent benchmarks, opened up

**Website: https://prince-sharma.github.io/agent-benchmarks/**

AI models are ranked by benchmark scores, but you rarely get to see what they were asked to do. This site shows you: read the real tasks, look through the files the model was given, replay every step it took, and see how its work was marked.

Start with [one task, start to finish](https://prince-sharma.github.io/agent-benchmarks/#example), or [browse 100 tasks](https://prince-sharma.github.io/agent-benchmarks/apex-agents-pro/tasks/).

New to this? Read [How to read an AI agent benchmark](https://prince-sharma.github.io/agent-benchmarks/guide/).

| Benchmark | What it tests | Tasks | Runs to replay | |
|---|---|---|---|---|
| [AutomationBench-AA](automationbench/) | Office chores with rules nobody mentions | 30 | 150 | [Overview and video](https://prince-sharma.github.io/agent-benchmarks/automationbench/) |
| [RevenueBench](revenuebench/) | Sales work while the facts keep changing | 36 | 6 | [Overview and video](https://prince-sharma.github.io/agent-benchmarks/revenuebench/) |
| [APEX-Agents-Pro](apex-agents-pro/) | Office work in ten fields, where the request is often wrong | 100 | 17 | [Overview and video](https://prince-sharma.github.io/agent-benchmarks/apex-agents-pro/) |
| [APEX-Agents](apex-agents/) | Banking, consulting and legal work | 480 | 28 | [Overview and video](https://prince-sharma.github.io/agent-benchmarks/apex-agents/) |

Our scores come from small local runs, often with a different judge. They are not official results. Each page lists what differs.

## Run one yourself

AutomationBench is the easiest start: no Docker, and the grader is plain code. You need Python and [uv](https://docs.astral.sh/uv/).

```bash
./setup.sh automationbench
```
```bash
cd automationbench/AutomationBench && uv sync && uv run python ../tools/validate_grader.py
```

To run a model, copy `.env.example` to `.env`, add a key, and follow the [AutomationBench README](automationbench/README.md). The scripts call [Sarvam's API](https://docs.sarvam.ai/). Any OpenAI-compatible API works if you change the address and model name.

## What's where

| Path | What |
|---|---|
| `docs/` | The website, built by `site/build.py`. Don't edit it by hand. |
| `site/` | Page sources: one TOML file per benchmark, the landing page, the task pages, the guide |
| `<benchmark>/` | Run scripts, tools, notes, explorer source and video source |
| `setup.sh` | Fetches the upstream benchmark code, which isn't copied into this repository |
| `AGENTS.md` | Lessons and gotchas from running these |
| `CONTRIBUTING.md` | How to add a benchmark |

## What isn't here

- **RevenueBench rubrics and reference solutions.** Its authors ask people not to publish them.
- **APEX-Agents rubrics and expert answers**, except for the 13 tasks we ran. Its authors ask that the dataset isn't scraped.
- **Raw run folders.** The explorers hold a readable copy of every run.

Please don't train on the benchmark data in this repository. Credits and licences are in [THIRD_PARTY.md](THIRD_PARTY.md).
