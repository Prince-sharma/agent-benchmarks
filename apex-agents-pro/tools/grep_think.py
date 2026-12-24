#!/usr/bin/env python3
"""Search a run's reasoning.   python3 tools/grep_think.py <run prefix> <regex> [chars of context]"""
import json, re, sys
from pathlib import Path
D = Path(__file__).resolve().parent.parent / "viewer/data/runs"; k = int(sys.argv[3]) if len(sys.argv) > 3 else 220
for p in sorted(D.glob(sys.argv[1] + "*.json")):
    r = json.loads(p.read_text()); print("==", r["id"])
    for i, s in enumerate(r["steps"]):
        last = -999
        for m in re.finditer(sys.argv[2], s["think"], re.I):
            if m.start() - last < k: continue
            last = m.start(); print(f"  turn {i+1}:", s["think"][max(0, m.start() - k):m.end() + k].replace("\n", " "), "\n")
