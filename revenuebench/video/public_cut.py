#!/usr/bin/env python3
"""Public version of the video, without the four grading close-ups: they show rubric text, which RevBench asks
people not to publish. Run after make_video.py has rendered the full video. Prints chapter times for site/benchmarks/revenuebench.toml."""
import subprocess
from pathlib import Path
H = Path(__file__).resolve().parent
clips = [Path(l.split("'")[1]) for l in (H / "build/concat.txt").read_text().splitlines()]
last = {c.stem.split("_")[0]: c for c in clips}                       # last clip of each scene
drop = {last[s] for s in ("14", "16", "18", "20")}                    # the replays end on the grading tab
keep = [c for c in clips if c not in drop]
assert len(clips) == 108 and len(keep) == 104, "scene list changed: check which clips show the grading tab"
(H / "build/concat_public.txt").write_text("".join(f"file '{c}'\n" for c in keep))
out = H / "revenuebench_explainer_public.mp4"
for lst, o in ((H / "build/concat.txt", H / "revenuebench_explainer.mp4"), (H / "build/concat_public.txt", out)):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", "-movflags", "+faststart", str(o)], check=True)
t, seen = 0.0, None
for c in keep:
    if (s := c.stem.split("_")[0]) != seen: print(f"{t:7.1f}  scene {s}"); seen = s
    t += float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(c)]))
print(f"{t:7.1f}  end")
