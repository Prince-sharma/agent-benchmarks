#!/usr/bin/env python3
"""Print what each run missed and why.   python3 tools/misses.py [run prefix ...]"""
import json, sys
from pathlib import Path
D = Path(__file__).resolve().parent.parent / "viewer/data"
for p in sorted((D / "runs").glob("*.json")):
    if sys.argv[1:] and not any(p.name.startswith(a) for a in sys.argv[1:]): continue
    r = json.loads(p.read_text()); w = json.loads((D / f"worlds/{r['world']}.json").read_text()); C = {c["id"]: c for c in w["rubric"]}
    print(f"\n== {r['id']}: {r['reward']:.3f}, core missed {r['core_failed']}/{r['core']}, {len(r['steps'])} turns, files opened {r['opened']}/{r['files']}")
    for v in r["verdicts"]:
        c = C[v["id"]]
        if v["met"] and not c["core"]: continue
        print("  ", "met " if v["met"] else "MISS", "CORE" if c["core"] else "    ", f"{c['share']:.3f}", c["text"][:230], "\n        ->", v["reason"][:330].replace("\n", " "), "" if not c["refs"] or v["met"] else f"[unopened: {[x.rsplit('/',1)[-1] for x in c['refs'] if x not in r['first']]}]")
