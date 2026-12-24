#!/usr/bin/env python3
"""
Collect APEX-Agents dataset metadata (all worlds/tasks from HF) + local runs (../runs/*)
into viewer/data/ so index.html can browse: Worlds -> Tasks -> Runs -> Trajectory steps.

Run:  cd archipelago/grading && uv run python ../../viewer/build.py     (needs HF login for the gated dataset)
"""

import json
from pathlib import Path

from deliverables import changes

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / "runs"
DATA = Path(__file__).resolve().parent / "data"
HF_DATASET = "mercor/apex-agents"
PRICES = json.loads((ROOT / "notes" / "prices_inr.json").read_text())  # INR per 1M tokens: input, cached, output


def hf_file(name):
    from huggingface_hub import hf_hub_download
    return hf_hub_download(HF_DATASET, name, repo_type="dataset")


def text_of(content):
    """Flatten OpenAI/LiteLLM content (str | list of blocks) into a string."""
    if content is None:
        return ""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        out = []
        for b in content:
            if isinstance(b, dict):
                if b.get("type") == "text":
                    out.append(b.get("text", ""))
                elif b.get("type") in ("image_url", "image"):
                    out.append("[image]")
                else:
                    out.append(json.dumps(b)[:2000])
            else:
                out.append(str(b))
        return "\n".join(out)
    return json.dumps(content)


def parse_args(s):
    if isinstance(s, dict):
        return s
    try:
        return json.loads(s)
    except Exception:
        return {"_raw": s}


def pretty_result(text):
    """Tool results are often JSON with long escaped strings; render them as readable text."""
    t = (text or "").strip()
    if not t or t[0] not in "[{":
        return text
    try:
        obj = json.loads(t)
    except Exception:
        return text

    def fmt(o, ind=0):
        pad = "  " * ind
        if isinstance(o, dict):
            out = []
            for k, v in o.items():
                if isinstance(v, (dict, list)) and v:
                    out.append(f"{pad}{k}:\n{fmt(v, ind + 1)}")
                elif isinstance(v, str) and "\n" in v:
                    out.append(f"{pad}{k}:\n{v}")
                else:
                    out.append(f"{pad}{k}: {v}")
            return "\n".join(out)
        if isinstance(o, list):
            return "\n".join(f"{pad}- " + fmt(x, ind + 1).lstrip() for x in o)
        return f"{pad}{o}"

    return fmt(obj)


def steps_from_messages(messages):
    """Group the flat message list into steps: one assistant turn + the tool results it caused."""
    steps, cur = [], None
    results_by_id = {}
    for m in messages:
        role = m.get("role")
        if role in ("system", "user") and not steps and cur is None:
            continue
        if role == "assistant":
            reasoning = m.get("reasoning_content") or ""
            if not reasoning and m.get("thinking_blocks"):
                reasoning = "\n".join(b.get("thinking", "") for b in m["thinking_blocks"] if isinstance(b, dict))
            calls = []
            for tc in m.get("tool_calls") or []:
                fn = tc.get("function", {})
                calls.append({"id": tc.get("id"), "name": fn.get("name"), "args": parse_args(fn.get("arguments"))})
            cur = {"reasoning": reasoning, "text": text_of(m.get("content")), "calls": calls}
            steps.append(cur)
        elif role == "tool":
            res = {"id": m.get("tool_call_id"), "name": m.get("name"), "content": pretty_result(text_of(m.get("content")))}
            results_by_id[res["id"]] = res
        elif role == "user" and steps:
            steps.append({"reasoning": "", "text": "", "calls": [], "user": text_of(m.get("content"))})
    for st in steps:
        for c in st["calls"]:
            r = results_by_id.get(c["id"])
            c["result"] = r["content"] if r else None
    return steps


def classify(name):
    n = (name or "").lower()
    for key, cat in [("final_answer", "answer"), ("todo", "plan"), ("toolbelt", "meta"),
                     ("sheet", "sheets"), ("excel", "sheets"), ("doc", "docs"), ("slide", "slides"),
                     ("pdf", "pdf"), ("mail", "mail"), ("calendar", "calendar"), ("chat", "chat"),
                     ("code", "code"), ("python", "code"), ("file", "files"), ("edgar", "web")]:
        if key in n:
            return cat
    return "other"


def _rationale(v):
    for k in ("grade_rationale", "judge_grade_explanation", "explanation", "rationale"):
        x = v.get(k)
        if isinstance(x, str) and x.strip() and not x.strip().startswith("{"):
            return x
    return json.dumps(v)[:3000]


def _final_answer(traj, steps):
    fa = traj.get("final_answer") or (traj.get("output") or {}).get("final_answer")
    if fa:
        return fa
    for st in reversed(steps):
        for c in st["calls"]:
            if c["name"] == "final_answer":
                a = c["args"]
                return a.get("answer") or a.get("final_answer") or json.dumps(a, indent=2)
    return None


def build_run(d: Path):
    meta = json.load(open(d / "meta.json"))
    traj = json.load(open(d / "trajectory.json")) if (d / "trajectory.json").exists() else {}
    grades = json.load(open(d / "grades.json")) if (d / "grades.json").exists() else None
    steps = steps_from_messages(traj.get("messages", []))
    for st in steps:
        for c in st["calls"]:
            c["cat"] = classify(c["name"])
    rubric = {r["verifier_id"]: r["criteria"] for r in meta["task"]["rubric"]}
    verdicts = []
    if grades:
        for vr in grades.get("verifier_results", []):
            v = vr.get("verifier_result_values") or {}
            for k in ("judge_grade_explanation", "explanation", "rationale", "grade_rationale"):
                if isinstance(v.get(k), str) and v[k].strip().startswith("{"):
                    try:
                        v = {**v, **json.loads(v[k])}
                    except Exception:
                        pass
            verdicts.append({"criteria": rubric.get(vr["verifier_id"], vr["verifier_id"]),
                             "score": vr.get("score"),
                             "rationale": _rationale(v)})
    given = {}
    if (d / "task_files.json").exists():
        tid = meta["task"]["task_id"]
        given = {n: open(hf_file(f"task_files/{tid}/{n}"), "rb").read() for n in json.load(open(d / "task_files.json"))}
    files = changes(d / "world_snapshot.zip", d / "final_snapshot.zip", given) if (d / "final_snapshot.zip").exists() else []
    if (d / "files.json").exists():  # saved list, for runs whose snapshots are gone
        files = json.load(open(d / "files.json"))
    usage = traj.get("usage") or {}
    log = usage.pop("call_log", None) or []
    pi, pc, po = PRICES[meta["model"]]
    cached = usage.get("cached_tokens") or 0
    inr = ((usage.get("prompt_tokens") or 0) - cached) * pi / 1e6 + cached * pc / 1e6 + (usage.get("completion_tokens") or 0) * po / 1e6
    limit = meta.get("max_tokens")
    cut_off = sum(1 for c in log if limit and (c.get("completion_tokens") or 0) >= limit)
    return {
        "id": d.name,
        "task_id": meta["task"]["task_id"],
        "model": meta["model"],
        "judge": meta.get("judge"),
        "status": traj.get("status") or meta.get("status"),
        "error": traj.get("error"),
        "time_elapsed": traj.get("time_elapsed") or meta.get("agent_seconds"),
        "usage": usage,
        "final_answer": _final_answer(traj, steps),
        "score": (grades or {}).get("scoring_results", {}).get("final_score"),
        "verdicts": verdicts,
        "system_prompt": text_of((traj.get("messages") or [{}])[0].get("content")) if traj.get("messages") else "",
        "steps": steps,
        "world_files": json.load(open(d / "world_files.json")) if (d / "world_files.json").exists() else [],
        "task_files": json.load(open(d / "task_files.json")) if (d / "task_files.json").exists() else [],
        "files": files,
        "inr": round(inr, 2),
        "cut_off": cut_off,
        "max_steps": meta.get("max_steps", 50),
        "regrades": [json.load(open(g)).get("scoring_results", {}).get("final_score") for g in sorted(d.glob("grades_regrade*.json"))],
        "started_at": meta.get("started_at"),
    }


def main():
    DATA.mkdir(parents=True, exist_ok=True)
    (DATA / "runs").mkdir(exist_ok=True)
    tasks = json.load(open(hf_file("tasks_and_rubrics.json")))
    worlds = json.load(open(hf_file("world_descriptions.json")))

    notes = json.loads((Path(__file__).resolve().parent / "notes.json").read_text())
    runs_by_task = {}
    for d in sorted(RUNS.glob("*")) if RUNS.exists() else []:
        if not (d / "meta.json").exists() or not json.load(open(d / "meta.json")).get("finished_at"):
            continue  # not a run, or still going
        try:
            r = build_run(d)
        except Exception as e:  # keep the viewer usable if one run is half-written
            print("skip", d.name, e)
            continue
        r["caveat"] = notes["caveats"].get(d.name)
        json.dump(r, open(DATA / "runs" / f"{d.name}.json", "w"))
        runs_by_task.setdefault(r["task_id"], []).append(
            {"id": r["id"], "model": r["model"], "status": r["status"], "score": r["score"],
             "verdicts": [v["score"] >= .999 for v in r["verdicts"]] or None,
             "passed": sum(v["score"] >= .999 for v in r["verdicts"]), "criteria": len(r["verdicts"]),
             "secs": r["time_elapsed"], "inr": r["inr"], "cut_off": r["cut_off"], "max_steps": r["max_steps"],
             "n_files": len(r["files"]), "n_steps": len(r["steps"]), "n_calls": sum(len(s["calls"]) for s in r["steps"])})

    for f in (DATA / "runs").glob("*.json"):
        if not (RUNS / f.stem).exists():
            f.unlink()
    index = {
        "sample": notes["sample"], "findings": notes["findings"],
        "worlds": [{"world_id": w["world_id"], "world_name": w["world_name"], "domain": w["domain"],
                    "description": w["world_description"], "apps": [a["service_name"] for a in w.get("apps", [])]}
                   for w in worlds],
        "tasks": [{"i": i, "task_id": t["task_id"], "task_name": t["task_name"], "world_id": t["world_id"],
                   "domain": t["domain"], "prompt": t["prompt"], "expected_output": t["expected_output"],
                   "gold_response": t.get("gold_response"), "gold_response_type": t.get("gold_response_type"),
                   "has_input_files": bool(t.get("task_input_files")),
                   "rubric": [r["criteria"] for r in t["rubric"]],
                   "note": notes["tasks"].get(str(i)),
                   "runs": runs_by_task.get(t["task_id"], [])}
                  for i, t in enumerate(tasks)],
    }
    json.dump(index, open(DATA / "index.json", "w"))
    n = sum(len(v) for v in runs_by_task.values())
    print(f"viewer data: {len(worlds)} worlds, {len(tasks)} tasks, {n} runs -> {DATA}")


if __name__ == "__main__":
    main()
