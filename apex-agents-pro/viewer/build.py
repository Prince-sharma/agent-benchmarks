#!/usr/bin/env python3
"""Build viewer/data/ from the dataset and jobs/.

    uv run --no-project --with openpyxl --with pillow python viewer/build.py

  index.json            tasks, runs and results
  worlds/<id>.json      brief, file list, apps, rubric
  files/<sha>.json      one document, spreadsheet or text file (shared between worlds)
  img/<sha>-<n>.webp    page images
  runs/<id>.json        every turn, the files it touched, what it produced, the verdicts
Prints PROBLEMS if a score we recompute differs from the grader's.
"""
import ast, hashlib, json, re, shutil, tomllib
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from convert import CACHE, IMG, convert, sha
import worlds

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = HERE / "data"
DS = ROOT / "dataset"
NOTES = json.loads((HERE / "notes.json").read_text())
PRICE = json.loads((ROOT / "notes/prices_inr.json").read_text())
KEEP = 24_000  # characters of one tool result kept for replay
problems = []


def dump(o, p):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(o, ensure_ascii=False, separators=(",", ":")))


def rubric(t):
    b = json.loads((t / "tests/inputs/banding.json").read_text())
    out = []
    for p in sorted((t / "tests/rubric").glob("ver_*")):
        if p.suffix == ".toml":
            c = tomllib.loads(p.read_text())["criterion"][0]
            a = c.get("annotations", {})
            refs = [f.split("/reference_documents/")[1].removesuffix(".md") for f in c["files"] if "/reference_documents/" in f]
            refs += [f.split("/inputs/references/")[1] for f in c["files"] if "/inputs/references/" in f]
            row = {"text": c["description"], "why": (a.get("studio_criteria_explanation") or "").strip(), "severity": a.get("studio_severity_level"), "refs": refs, "how": "judge"}
        else:
            cfg = json.loads(ast.literal_eval(re.search(r'json\.loads\((".*")\)', p.read_text())[1]))
            row = {"text": cfg["criteria"], "why": "", "severity": None, "refs": [], "how": "app state"}
        out.append({"id": p.stem, "share": b["shares"][p.stem], "core": p.stem in b["core"], **row})
    assert len(out) == len(b["shares"]), t
    return sorted(out, key=lambda c: (-c["core"], -c["share"])), b


def slim(o, depth=0):
    """App records for browsing: drop empty values."""
    if isinstance(o, dict): return {k: slim(v, depth + 1) for k, v in o.items() if v not in (None, "", [], {}) and "base64" not in k.lower()}
    if isinstance(o, list): return [slim(v, depth + 1) for v in o[:400]]
    return o


def world(t):
    wid, env = t.name[5:13], t / "environment"
    base = env / "filesystem"
    files = sorted(p for p in base.rglob("*") if p.is_file())
    recs = convert(files)
    out = []
    for p in files:
        h = sha(p)
        r = recs[h]
        out.append({"path": str(p.relative_to(base)), "sha": h, "size": p.stat().st_size, "kind": r["kind"], "n": len(r.get("pages") or r.get("sheets") or [1])})
    crit, band = rubric(t)
    apps = {p.parent.name: slim(json.loads(p.read_text())) for p in sorted((env / ".apps_data").glob("*/seed_baseline.json"))} if (env / ".apps_data").exists() else {}
    cfg = tomllib.loads((t / "task.toml").read_text())
    known = {f["path"] for f in out}
    for c in crit: c["refs"] = [r for r in dict.fromkeys(c["refs"]) if r in known]
    return {"id": wid, "task_id": t.name, "domain": cfg["metadata"]["category"], **NOTES["worlds"][wid], "prompt": (t / "instruction.md").read_text().strip(),
            "servers": [s["name"] for s in cfg["environment"]["mcp_servers"]], "files": out, "apps": apps, "rubric": crit, "caps": band["caps"]}


def finder(files):
    """Which world files does a piece of text name? Full path first, then a file name that is unique in this world."""
    names = Counter(f["path"].rsplit("/", 1)[-1] for f in files)
    pats = [(f["path"], f["path"].rsplit("/", 1)[-1]) for f in files]
    def find(s):
        return [p for p, n in pats if p in s or (names[n] == 1 and n in s)]
    return find


SAVES = re.compile(r"\.save\(|to_excel|write_text|SaveAs")
LOADS = re.compile(r"load_workbook|read_csv|read_excel|read_text|open\(|Document\(|Presentation\(|ZipFile|PdfReader|pdftotext|^\s*(cd [^&]*&&\s*)?(python\S*|cat|head|sed|grep)\s|^\s*\w+\s*=\s*r?['\"][^'\"]*['\"]\s*$", re.M)


def only_cited(name, args, p):
    """Code that builds a document often names files as its sources. That isn't reading them, unless a line also loads the file."""
    a = args.get("request") if isinstance(args.get("request"), dict) else args
    src = a.get("code") or a.get("command") or ""
    if not name.startswith("code_") or not isinstance(src, str) or not SAVES.search(src): return False
    n = p.rsplit("/", 1)[-1]
    return not any(n in l and LOADS.search(l) for l in src.split("\n"))


def verdicts(d):
    """{criterion id: (value, reasoning)} from RewardKit's details."""
    out = {}
    def walk(o):
        if isinstance(o, list): [walk(x) for x in o]
        elif isinstance(o, dict):
            for c in o.get("criteria") or []:
                if isinstance(c, dict) and "value" in c: out[c["name"]] = (float(c["value"]), c.get("reasoning") or "")
            for k, v in o.items():
                if k == "components":
                    for c in v:
                        inner = (c.get("detail") or {}) if isinstance(c, dict) else {}
                        cs = inner.get("criteria") if isinstance(inner, dict) else None
                        if cs and len(cs) == 1: out[c["name"]] = (float(cs[0]["value"]), cs[0].get("reasoning") or "")
                        else: walk(inner)
                elif k != "criteria": walk(v)
    walk(d)
    return out


def run(job, w):
    trial = next(p for p in job.iterdir() if p.is_dir() and p.name.startswith("task-"))
    rid = job.name
    model = rid.split("__", 1)[1]
    res = json.loads((trial / "result.json").read_text())
    tj = json.loads((trial / "agent/trajectory.json").read_text())
    find = finder(w["files"])
    steps, first, seen_named = [], {}, {}
    for s in tj["steps"]:
        if s["source"] != "agent": continue
        obs = {r["source_call_id"]: r["content"] for r in (s.get("observation") or {}).get("results", [])}
        calls = []
        for c in s.get("tool_calls") or []:
            args, result = c["arguments"], obs.get(c["tool_call_id"], "") or ""
            blob = json.dumps(args, ensure_ascii=False).replace("\\\\", "\\").replace('\\"', '"')
            name = c["function_name"]
            listing = bool(re.search(r"list_files|list_directory|search_files|get_directory_tree", name))
            named = find(blob)
            shown = [p for p in find(result) if p not in named]
            cited = [] if listing else [p for p in named if only_cited(name, args, p)]
            opened = [] if listing else [p for p in named if p not in cited]
            for p in opened: first.setdefault(p, len(steps))
            for p in shown + (named if listing else []): seen_named.setdefault(p, len(steps))
            calls.append({"name": name, "args": args, "result": result[:KEEP], "cut": max(0, len(result) - KEEP), "opened": opened, "cited": cited, "named": shown})
        steps.append({"think": s.get("reasoning_content") or "", "say": s.get("message") or "", "calls": calls})
    if len(steps) > 1 and not steps[-1]["calls"] and any(c["name"] == "final_answer" for c in steps[-2]["calls"]):
        steps[-2]["say"] = steps[-2]["say"] or steps[-1]["say"]; steps.pop()  # the adapter repeats the final answer as its own step
    extra = tj.get("extra") or {}

    # what it left behind
    outs = []
    art = trial / "artifacts"
    made = [p for p in art.rglob("*") if p.is_file() and p.suffix.lower() in (".docx", ".xlsx", ".pptx", ".pdf", ".md", ".txt", ".csv") and "logs" not in p.relative_to(art).parts] if art.exists() else []
    recs = convert(made) if made else {}
    for p in made: outs.append({"name": p.name, "sha": sha(p), "kind": recs[sha(p)]["kind"], "size": p.stat().st_size})

    # verdicts, and the score worked out again from them
    ver = trial / "verifier"
    reward = json.loads((ver / "reward.json").read_text())["reward"] if (ver / "reward.json").exists() else None
    vd = verdicts(json.loads((ver / "reward-details.json").read_text())) if (ver / "reward-details.json").exists() else {}
    vs = []
    for c in w["rubric"]:
        v = vd.get(c["id"])
        vs.append({"id": c["id"], "met": bool(v and v[0] >= 0.5), "value": v[0] if v else 0.0, "reason": v[1] if v else "Not judged: the file this check needs was missing or unchanged, so it failed automatically."})
    val = {v["id"]: v["value"] for v in vs}
    share = sum(c["share"] * val[c["id"]] for c in w["rubric"])
    core_failed = sum(1 for c in w["rubric"] if c["core"] and val[c["id"]] < 0.5)
    factor = w["caps"][min(core_failed, len(w["caps"]) - 1)]
    mine = min(1, max(0, share * factor))
    if reward is not None and abs(mine - reward) > 1e-6: problems.append(f"{rid}: we get {mine:.4f}, grader says {reward:.4f}")
    crit_failed = sum(1 for c in w["rubric"] if (c["severity"] == "Critical" or (c["severity"] is None and c["core"])) and val[c["id"]] < 0.5)

    began = datetime.fromisoformat(res["started_at"].replace("Z", "+00:00")).timestamp()  # an earlier, abandoned attempt has the same run name
    USAGE[rid] = [r for r in USAGE[rid] if r["t"] >= began]
    use = [r for r in USAGE[rid] if r["role"] == "agent" and r.get("usage")]
    inp = sum(r["usage"]["prompt_tokens"] for r in use); cach = sum((r["usage"].get("prompt_tokens_details") or {}).get("cached_tokens") or 0 for r in use)
    outp = sum(r["usage"]["completion_tokens"] for r in use)
    pi, pc, po = PRICE[model]
    ex = (res.get("exception_info") or {})
    if any(r.get("status") == 402 for r in USAGE[rid]): problems.append(f"{rid}: ran out of credits, not a valid run")
    summ = {"id": rid, "world": w["id"], "model": model, "reward": reward, "share": share, "core_failed": core_failed, "core": sum(c["core"] for c in w["rubric"]),
            "factor": factor, "strict": 0.0 if crit_failed else share, "crit_failed": crit_failed, "met": sum(v["met"] for v in vs), "n": len(vs), "steps": len(steps),
            "calls": sum(len(s["calls"]) for s in steps), "status": extra.get("status"), "error": ex.get("exception_type"), "secs": extra.get("time_elapsed"),
            "opened": len(first), "files": len(w["files"]), "tokens": {"in": inp, "cached": cach, "out": outp}, "cost": ((inp - cach) * pi + cach * pc + outp * po) / 1e6,
            "length_stops": sum(1 for r in use if r.get("finish") == "length"), "bad_replies": sum(1 for r in USAGE[rid] if r["role"] == "agent" and r.get("status") != 200),
            "judge_length_stops": sum(1 for r in USAGE[rid] if r["role"] == "judge" and r.get("finish") == "length")}
    for i, r in enumerate(x for x in USAGE[rid] if x["role"] == "agent" and x.get("status") == 200):
        if i < len(steps): steps[i]["out"] = (r.get("usage") or {}).get("completion_tokens")
    same = {f["sha"] for f in w["files"]}  # with nothing handed in, Harbor saves the whole world folder
    outs = [o for o in outs if o["sha"] not in same]
    dump({**summ, "steps": steps, "first": first, "listed": seen_named, "outputs": outs, "verdicts": vs}, DATA / "runs" / f"{rid}.json")
    return summ


USAGE = defaultdict(list)
if (ROOT / "logs/usage.jsonl").exists():
    for l in (ROOT / "logs/usage.jsonl").read_text().splitlines():
        r = json.loads(l); USAGE[r["run"]].append(r)


def main():
    shutil.rmtree(DATA, ignore_errors=True)
    tasks = [DS / t for t in (ROOT / "tasks.txt").read_text().split()]
    ws = [world(t) for t in tasks]
    runs = []
    for w in ws:
        blob = json.dumps(w["apps"], sort_keys=True); ref = hashlib.sha256(blob.encode()).hexdigest()[:12]
        if w["apps"] and not (DATA / "apps" / f"{ref}.json").exists(): dump(w["apps"], DATA / "apps" / f"{ref}.json")
        dump({**w, "apps": {}, "apps_ref": ref} if w["apps"] else w, DATA / "worlds" / f"{w['id']}.json")
        for job in sorted((ROOT / "jobs").glob(f"{w['id']}__*")):
            if "incomplete" in job.name: continue
            if list(job.glob("task-*/verifier/reward.json")): runs.append(run(job, w))
            elif (next(job.glob("task-*/result.json"), None)): problems.append(f"{job.name}: no reward")
    used = {f["sha"] for w in ws for f in w["files"]} | {o["sha"] for r in runs for o in json.loads((DATA / "runs" / f"{r['id']}.json").read_text())["outputs"]}
    (DATA / "img").mkdir(parents=True, exist_ok=True); (DATA / "files").mkdir()
    for h in used:
        shutil.copy(CACHE / f"{h}.json", DATA / "files")
        for p in IMG.glob(f"{h}-*.webp"): shutil.copy(p, DATA / "img")
    models = []
    for m in NOTES["models"]:
        rs = [r for r in runs if r["model"] == m["id"]]
        if rs: models.append({**m, "n": len(rs), **{k: sum(r[k] or 0 for r in rs) / len(rs) for k in ("reward", "share", "strict", "steps", "cost", "secs")}, "tokens": sum(r["tokens"]["in"] + r["tokens"]["out"] for r in rs) / len(rs)})
    dump({"worlds": [{k: v for k, v in w.items() if k not in ("files", "apps", "rubric", "servers")} | {"n_files": len(w["files"]), "folders": sorted(Counter(f["path"].split("/")[0] for f in w["files"]).items()),
                      "apps": sorted(w["apps"]), "n_criteria": len(w["rubric"]), "n_core": sum(c["core"] for c in w["rubric"])} for w in ws],
          "runs": runs, "models": models, "leaderboard": NOTES["leaderboard"]}, DATA / "index.json")
    worlds.main()
    for r in runs: print(f"{r['id']:<44} reward {r['reward']:.3f}  rubric {r['share']:.3f}  strict {r['strict']:.3f}  core missed {r['core_failed']}/{r['core']}  {r['steps']} turns  ₹{r['cost']:.2f}  {r['status']} {r['error'] or ''} len={r['length_stops']} bad={r['bad_replies']} jlen={r['judge_length_stops']}")
    print("PROBLEMS:\n  " + "\n  ".join(problems) if problems else "no problems")
    print(f"{sum(p.stat().st_size for p in DATA.rglob('*') if p.is_file())/1e6:.0f} MB in viewer/data")


if __name__ == "__main__":
    main()
