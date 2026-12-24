#!/usr/bin/env python3
"""Render part 2 of the APEX video with the AutomationBench renderer. The viewer must be on :8765.
    cd apex-agents/archipelago/grading && uv run python ../../video/part2/make_video.py [scene ids...]"""
import importlib.util
from pathlib import Path
H = Path(__file__).resolve().parent; R = H.parents[2] / "automationbench/video"
s = importlib.util.spec_from_file_location("render", R / "make_video.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
m.HERE, m.BUILD, m.OUT = H, H.parent / "build/part2", H.parent / "apex_agents_part2.mp4"
m.AUDIO, m.FRAMES, m.CLIPS = (m.BUILD / x for x in ("audio", "frames", "clips"))
m.SLIDE_CSS = (H / "slide.css").read_text() + "\ntable.res td{font-size:30px;padding:12px 18px} .small{font-size:26px;color:var(--mute)} td.p{color:var(--ok);font-weight:700} td.f{color:var(--bad);font-weight:700}"
if __name__ == "__main__":
    m.main()
