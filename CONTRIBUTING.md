# Add a benchmark

The full procedure, with checks for each step, is in [`.claude/skills/add-benchmark/SKILL.md`](.claude/skills/add-benchmark/SKILL.md). It is written for a coding agent, and works just as well for a person. In short:

1. **Research it.** Read the paper, the leaderboard and the grading code.
2. **Test the grader.** A perfect answer should score full marks, and an empty one about zero.
3. **Run it**, then read the transcripts of the low scores.
4. **Build the explorer** in `<benchmark>/viewer/` and the video in `<benchmark>/video/`. Copy `automationbench/` as a template.
5. **Check what may be published.** Read the licence and the README for any request about rubrics, solutions or scraping.
6. **Add it to the website:**
   - `site/benchmarks/<benchmark>.toml`: copy an existing file and fill it in.
   - `site/posters/<benchmark>.jpg`: a 1280×720 frame from the video.
   - In `site/build.py`, add the benchmark to `PUBLISH` with a function that removes anything that shouldn't be public. If something is removed, add a test for it to `check()`.
   - Add the upstream repository to `setup.sh` and `.gitignore`, a row to `README.md`, and an entry to `THIRD_PARTY.md`.

Build and preview:

```bash
python3 site/build.py
```
```bash
python3 -m http.server 8770 -d docs
```

The build needs each benchmark's full explorer data in `<benchmark>/viewer/data/`, which isn't in the repository because some of it can't be published. To fix a mistake on a page, open an issue or edit the files in `site/`, and a maintainer will rebuild.
