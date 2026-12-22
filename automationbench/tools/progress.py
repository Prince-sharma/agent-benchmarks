"""How the current runs are doing, from their telemetry: python3 tools/progress.py [repeat]"""
import glob, json, sys, time
from pathlib import Path
rep = sys.argv[1] if len(sys.argv) > 1 else "1"
root = Path(__file__).resolve().parent.parent / "runs"
for f in sorted(root.glob(f"*/r{rep}.telemetry.events.jsonl")):
    pend, n, bad, last = {}, 0, 0, 0
    for l in open(f):
        e = json.loads(l)
        if e.get("event") == "call_start": pend[e["call_id"]] = e["ts"]
        if e.get("event") == "call_end":
            pend.pop(e["call_id"], 0); n += 1; last = e["ts"]; bad += e["outcome"] != "success"
    ck = f.parent / f"r{rep}.json.ckpt" / "results.jsonl"
    done = 30 if (f.parent / f"r{rep}.json").exists() else (sum(1 for _ in open(ck)) if ck.exists() else 0)
    now = time.time()
    print(f"{f.parent.name:26} tasks {done:2}/30  calls {n:4} (failed {bad})  waiting on {len(pend)}: {sorted((round(now - x) for x in pend.values()), reverse=True)}s")
