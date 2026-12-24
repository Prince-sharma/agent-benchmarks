# APEX-Agents-Pro

[APEX-Agents-Pro](https://huggingface.co/datasets/mercor/apex-agents-pro) is Mercor's benchmark of professional work. An agent gets a company's files, and sometimes its business apps, plus one request. The request usually takes something for granted that the files don't support. The agent has to do the work and notice the problem.

We have run 10 of the 100 public tasks with the newest DeepSeek V4.1 Flash release (1214), and 7 of those with an older one (1017). All 100 tasks can be browsed. [Overview, video and explorer](https://prince-sharma.github.io/agent-benchmarks/apex-agents-pro/).

## Results

Ten tasks, one from each field, one run each. The other 90 are waiting for API credit.

| Field | Task | 1214 | Core checks missed | Leaderboard style | 1017 |
|---|---|---|---|---|---|
| Insurance | Does last year's insurance program earn its bonus? | **94%** | 0 of 1 | 94% | not run |
| Sales & RevOps | Which advertisers are clear to renew? | **76%** | 0 of 2 | 0% | not run |
| Human Resources | Brief the site on a new night-shift pay rate | **68%** | 0 of 2 | 68% | 47% |
| Law | Reply to a jobs charity asking who got hired | **61%** | 1 of 1 | 0% | 95% |
| Physical Engineering | Send the contractor a breach notice today? | **44%** | 1 of 3 | 0% | 40% |
| Healthcare | Approve collecting a clinic's November fees | **40%** | 1 of 2 | 0% | 40% |
| Marketing & Growth | Which sales events should be renewed? | **38%** | 1 of 2 | 0% | 43% |
| Accounting | How much does the speedway owe for police cover? | **36%** | 2 of 3 | 0% | 31% |
| Investment Banking | Track the reserve for a customer claim in a company sale | **31%** | 2 of 3 | 0% | 31% |
| Corporate & Personal Finance | How much of the loan could spare cash repay? | **31%** | 1 of 1 | 0% | not run |
| **Average of the ten** | | **52%** | | **16%** | |

These are single runs, so treat them as examples. What we saw in the transcripts is in [notes/findings.md](notes/findings.md) and on the explorer's "How it works" page.

## Run it

You need Docker (about 25 GB of free disk), [Harbor](https://github.com/laude-institute/harbor) 0.27, `git-lfs`, `uv` and a key in `../.env` (see `../.env.example`).

```bash
../setup.sh apex-agents-pro
```

```bash
python3 tools/relay.py
```

Leave the relay running and use a second terminal. The first run builds the images, which took us about 20 minutes.

```bash
./run.sh 7f3af5ee deepseekv4.1-flash-1214
```

```bash
LANES=4 APP_LANES=2 ./run_all.sh
```

`run_all.sh` skips finished runs, so you can stop it and start again. `ADD=1` adds lanes to a queue that is already running. A run takes 5 to 20 minutes, and we ran up to eight at once in 8 GB of Docker memory. A task cost us about ₹27, half of it for the judge, so budget about ₹2,700 for all 100. If the account runs out of credit, the queue stops and sets the affected runs aside.

## See the results

```bash
uv run --no-project --with openpyxl --with pillow python viewer/convert.py
```

```bash
uv run --no-project --with openpyxl --with pillow python viewer/build.py
```

```bash
python3 viewer/assemble.py && python3 viewer/serve.py
```

Then open http://localhost:8768. `build.py` works out every score again and prints `PROBLEMS` if one differs from the grader's. `convert.py` turns Word and PowerPoint files into pages with the LibreOffice inside a task image (`OFFICE_IMAGE`), so nothing needs installing.

Rebuild the video, with the viewer running:

```bash
python3 video/gen_traj_scenes.py
```

```bash
cd ../apex-agents/archipelago/grading && CAPTIONS=1 uv run python ../../../apex-agents-pro/video/make_video.py
```

`CAPTIONS=1` shows the script as captions with no voice. That is the published version, because the speech API account had no credit. Leave it out to add the voice.

## What's here

| Path | What it is |
|---|---|
| `tasks.txt` | All 100 tasks, in running order: one per field, one per company folder, then the rest |
| `run.sh`, `run_all.sh` | One run, or all of them |
| `tools/relay.py` | Adds the API key, sets the judge's output limit and logs token use, so containers never see the key |
| `tools/validate_grader.py` | Tests the grader with nothing, a good letter and a harmful one |
| `tools/check_pages.py` | Opens every kind of explorer page and reports errors |
| `viewer/worlds.py`, `viewer/worlds.json` | Group the 100 tasks into 19 worlds, one per company: file groups, evidence, search text and our introductions. Runs at the end of `build.py`, or alone in seconds |
| `viewer/` | The explorer. `notes.json` holds our plain-English summary of each task |
| `video/` | Slides, hand-written replay script and the renderer |
| `notes/` | Sources, leaderboard figures, prices |
| `dataset/`, `jobs/`, `logs/` | Upstream tasks and raw runs, not in git |

## How this differs from the official setup

- **10 tasks, one run each.** The leaderboard covers 200 tasks, 100 of them private, with four runs each.
- **Default thinking effort ("high").** Leaderboard models ran at their highest setting.
- **Same judge family, different provider.** The official judge is DeepSeek V4.1 Flash through OpenRouter. Ours is release 1214 through Sarvam. Both use low effort.
- **Different headline score.** We show the score from the grader that ships with the tasks. The leaderboard gives zero to any run that misses a Critical check. We work that out too, as "leaderboard style".
- **DeepSeek only.** DeepSeek V4 Pro and Kimi K3.1 Pro aren't enabled on our API key.
- The agent program, tasks, time limits and grading code are unchanged.

## Is the grader sound?

`tools/validate_grader.py` runs the real grader on the law task three ways. No letter scored 0. A letter we wrote to be correct scored 1.0. A letter that shared candidates' outcomes scored 0.44, with the core-check penalty applied. The dataset has no reference solutions, so the correct letter is ours.
