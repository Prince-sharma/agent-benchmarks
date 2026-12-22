#!/usr/bin/env python3
"""
Collect RevBench task metadata (all 36 tasks from RevBench/tasks) + local Harbor runs (jobs/*/*)
into viewer/data/ so index.html can browse: Explainer -> Tasks -> Runs -> step-by-step trajectory.

Run:  python3 viewer/build.py
"""

import json
import os
import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TASKS = ROOT / "RevBench" / "tasks"
JOBS = ROOT / "jobs"
DATA = Path(__file__).resolve().parent / "data"

FAMILY_LABEL = {
    "live": "Live workflow (CRM + late messages)",
    "crm": "CRM audit (live CRM + big deal folder)",
    "docs": "Documents only (no CRM)",
}
CANARY = re.compile(r"<!--.*?-->|^#.*canary.*$", re.S | re.M | re.I)


def clean(text):
    return CANARY.sub("", text or "").strip()


def read(p):
    try:
        return Path(p).read_text(encoding="utf-8", errors="replace")
    except FileNotFoundError:
        return ""


def jload(p, default=None):
    try:
        return json.loads(Path(p).read_text())
    except Exception:
        return default


# --------------------------------------------------------------------------- tasks
def task_record(tdir):
    t = tdir.name
    toml = tomllib.load(open(tdir / "task.toml", "rb"))
    env = tdir / "environment"
    fam = "live" if (env / "events").is_dir() else ("crm" if (env / "crm_cli.py").exists() else "docs")
    rubric = jload(tdir / "tests" / "rubric.json", {})
    checks = (jload(tdir / "tests" / "deterministic_checks.json", {}) or {}).get("checks", [])
    crits = []
    for c in rubric.get("criteria", []):
        crits.append({
            "id": c["id"], "weight": c.get("weight", 1), "critical": bool(c.get("critical")),
            "type": c.get("type") or "judge", "text": c.get("criterion", ""), "fail_if": c.get("fail_if"),
            "role": c.get("role"), "kind": c.get("kind"), "file": c.get("file"), "group": c.get("group"),
        })
    dchecks = [{"id": c["id"], "weight": c.get("weight", 1), "critical": bool(c.get("critical")),
                "type": c.get("type"), "text": c.get("description", "")} for c in checks]
    evidence = []
    ev = env / "evidence"
    for p in sorted(ev.rglob("*")):
        if p.is_file() and p.name != "CANARY.txt":
            evidence.append({"path": str(p.relative_to(ev)), "kb": round(p.stat().st_size / 1024, 1)})
    people = []
    pj = jload(env / "people" / "people.json", {})
    for x in (pj or {}).get("people", []):
        people.append({"name": x["name"], "role": x.get("role"), "channel": x.get("channel"),
                       "max_messages": x.get("max_messages"), "topics": len(x.get("topics", [])),
                       "max_topics": x.get("max_topics_per_message")})
    events = []
    em = jload(env / "events" / "manifest.json", {})
    for e in (em or {}).get("events", []):
        events.append({"id": e["id"], "requires": e.get("requires"), "banner": e.get("banner"),
                       "deliver_to": e.get("deliver_to"),
                       "body": clean(read(env / "events" / e["file"]))})
    md = toml.get("metadata", {})
    return {
        "id": t, "description": toml["task"].get("description", ""), "role": md.get("role"),
        "difficulty": md.get("difficulty"), "family": fam, "family_label": FAMILY_LABEL[fam],
        "capabilities": md.get("capabilities", []), "work_type": md.get("work_type"),
        "segment": md.get("segment"), "motion": md.get("motion"), "lifecycle": md.get("lifecycle"),
        "timeout_sec": toml.get("agent", {}).get("timeout_sec"),
        "instruction": clean(read(tdir / "instruction.md")), "readme": clean(read(tdir / "README.md")),
        "workspace": clean(read(env / "WORKSPACE.md")), "crm_access": clean(read(env / "CRM_ACCESS.md")),
        "evidence": evidence, "people": people, "events": events,
        "criteria": crits, "checks": dchecks,
        "grading": rubric.get("grading") or ("llm-judge" if fam == "live" else "rubric-judge+code"),
        "gates": rubric.get("gates"), "score_groups": rubric.get("score_groups"),
        "reference_facts": rubric.get("reference_facts"),
        "total_weight": sum(c["weight"] for c in crits) + sum(c["weight"] for c in dchecks),
    }


# --------------------------------------------------------------------------- runs
BANNER = re.compile(r"^[\s>*-]*(New (?:email|Slack|message|text|voicemail|calendar)[^\n]*saved to[^\n]*)", re.M)


def classify(keys):
    k = keys.strip()
    kl = k.lower()
    if not k or k in ("\n",) or re.fullmatch(r"(C-[a-z]|\s)+", k):
        return "wait"
    # judge by the shell command lines, not by heredoc bodies (file contents mention "inbox", "ask", …)
    cmd_lines, end = [], None
    for line in k.splitlines():
        if end is not None:
            if line.strip() == end:
                end = None
            continue
        cmd_lines.append(line)
        m = re.search(r"<<-?\s*['\"]?(\w+)['\"]?", line)
        if m:
            end = m.group(1)
    k = "\n".join(cmd_lines)
    kl = k.lower()
    if re.search(r"crm-cli\s+(update|create|delete|add|set)", k):
        return "crm_write"
    if re.search(r"(^|[\s;&|(])ask\s", k) or kl.startswith("ask "):
        return "ask"
    if re.search(r"(cat|tee)\s*(-a\s*)?>?\s*['\"]?(/app/)?output/|>\s*['\"]?(/app/)?output/", k):
        return "write"
    if re.search(r"(^|[\s;&|(])ask\s", k) or kl.startswith("ask "):
        return "ask"
    if re.search(r"(^|[\s;&|(])inbox\b", k):
        return "inbox"
    if "crm-cli" in k:
        if re.search(r"crm-cli\s+(update|create|delete|add|set)", k):
            return "crm_write"
        return "crm_read"
    if "/app/output" in k and re.search(r"(cat\s*>|cat\s*<<|tee |>\s*/app/output|write|save|to_excel|openpyxl|xlsx)", k, re.I):
        return "write"
    if re.search(r"\bpython3?\b", k):
        return "analysis"
    if re.search(r"\b(cat|less|head|tail|sed -n|grep|ls|find|wc|awk|column|nl|tree)\b", k):
        return "read"
    return "other"


def step_category(cats):
    for c in ("crm_write", "write", "ask", "inbox", "crm_read", "analysis", "read", "other", "wait"):
        if c in cats:
            return c
    return "other"


def parse_trajectory(traj):
    steps, seen = [], set()
    for s in traj.get("steps", []):
        if s.get("source") != "agent":
            continue
        msg = s.get("message") or ""
        analysis, plan = msg, ""
        m = re.match(r"\s*Analysis:\s*(.*?)\nPlan:\s*(.*)", msg, re.S)
        if m:
            analysis, plan = m.group(1).strip(), m.group(2).strip()
        calls = []
        for tc in s.get("tool_calls") or []:
            a = tc.get("arguments") or {}
            keys = a.get("keystrokes", "") if isinstance(a, dict) else str(a)
            name = tc.get("function_name")
            cat = "done" if name == "mark_task_complete" else classify(keys)
            calls.append({"name": name, "keys": keys, "cat": cat, "duration": a.get("duration") if isinstance(a, dict) else None})
        obs = "\n".join((r.get("content") or "") if isinstance(r.get("content"), str) else json.dumps(r.get("content"))
                        for r in (s.get("observation") or {}).get("results", []))
        banners = []
        for b in BANNER.findall(obs):  # a message counts once: the first turn it shows up (banner or `inbox`)
            k = b.split(" — ")[0].strip()
            if k not in seen:
                seen.add(k)
                banners.append(b.strip())
        cats = [c["cat"] for c in calls]
        if banners:
            cats.append("event")
        steps.append({
            "t": s.get("timestamp"), "analysis": analysis, "plan": plan,
            "reasoning": s.get("reasoning_content") or "", "calls": calls, "obs": obs,
            "events": banners, "cat": "event" if banners else step_category(cats),
            "complete": any(c["name"] == "mark_task_complete" for c in calls) or bool(re.search(r'"task_complete":\s*true', msg)),
            "metrics": s.get("metrics"),
        })
    return steps


def norm_report(rep, task):
    """Normalise the two grader report styles into a list of criterion verdicts."""
    out = {"reward": rep.get("reward"), "ungated": rep.get("ungated_reward"), "all_pass": rep.get("all_pass"),
           "critical_failed": rep.get("critical_failed") or [], "error": rep.get("error") or (rep.get("errors") or None),
           "items": [], "crm_changes": rep.get("crm_changes"), "events": rep.get("mid_task_events"),
           "colleagues": rep.get("colleagues")}
    crit_by_id = {c["id"]: c for c in task["criteria"]}
    check_by_id = {c["id"]: c for c in task["checks"]}
    rows = rep.get("results") or (rep.get("criteria") if not rep.get("judges") else None)
    if rows:  # multi_runtime style
        for r in rows:
            c = crit_by_id.get(r.get("id"), {})
            ev = r.get("evidence")
            if isinstance(ev, dict):  # judge: {present, evidence quote, reason, error}; code: {passed, row(s)}
                parts = [ev.get("reason"), f'quote: "{ev["evidence"]}"' if ev.get("evidence") else None,
                         ev.get("row") and f"row: {ev['row']}", ev.get("rows") and "rows: " + " | ".join(ev["rows"]),
                         ev.get("error") and f"judge error: {ev['error']}", ev.get("gated"), ev.get("group_withheld")]
                ev = " · ".join(p for p in parts if p) or json.dumps(ev)[:600]
            out["items"].append({"id": r.get("id"), "passed": bool(r.get("passed")), "weight": r.get("weight", c.get("weight")),
                                 "earned": r.get("earned_weight"), "type": r.get("type") or c.get("type"),
                                 "text": r.get("criterion") or c.get("text"), "critical": c.get("critical", False),
                                 "evidence": ev if isinstance(ev, str) else json.dumps(ev)[:900] if ev else ""})
    for j in rep.get("judges") or []:  # llm_grader style (one entry per judge)
        out["judge_model"] = j.get("model")
        for r in j.get("criteria") or j.get("results") or []:
            cid = r.get("id")
            c = crit_by_id.get(cid) or check_by_id.get(cid) or {}
            passed = r["verdict"].upper() == "PASS" if "verdict" in r else bool(r.get("pass", r.get("passed")))
            out["items"].append({"id": cid, "passed": passed, "weight": r.get("weight", c.get("weight")),
                                 "type": r.get("type") or ("deterministic" if cid in check_by_id else "judge"),
                                 "text": c.get("text") or r.get("criterion") or r.get("description", ""),
                                 "critical": c.get("critical", False),
                                 "evidence": r.get("rationale") or r.get("reason") or r.get("evidence") or r.get("detail") or ""})
        for r in j.get("checks") or j.get("deterministic") or []:
            cid = r.get("id")
            c = check_by_id.get(cid, {})
            out["items"].append({"id": cid, "passed": bool(r.get("pass", r.get("passed"))), "weight": r.get("weight", c.get("weight")),
                                 "type": "deterministic", "text": c.get("text") or r.get("description", ""),
                                 "critical": c.get("critical", False), "evidence": r.get("detail") or r.get("reason") or ""})
        break  # one judge locally
    if out["all_pass"] is None and out["items"]:
        out["all_pass"] = all(i["passed"] for i in out["items"])
    return out


def read_outputs(trial):
    files = []
    for base in (trial / "artifacts" / "app" / "output", trial / "artifacts" / "output"):
        if base.is_dir():
            for p in sorted(base.rglob("*")):
                if p.is_file():
                    rel = str(p.relative_to(base))
                    if p.suffix in (".md", ".txt", ".csv", ".json", ".eml", ".html"):
                        files.append({"path": rel, "text": read(p)[:60000]})
                    elif p.suffix == ".xlsx":
                        files.append({"path": rel, "text": xlsx_text(p)})
                    else:
                        files.append({"path": rel, "text": f"[{p.suffix} file, {p.stat().st_size} bytes]"})
            break
    return files


def xlsx_text(p):
    try:
        import openpyxl
    except ImportError:
        return "[xlsx — install openpyxl to preview]"
    try:
        wb = openpyxl.load_workbook(p, data_only=True)
        out = []
        for ws in wb.worksheets:
            out.append(f"## Sheet: {ws.title}")
            for row in ws.iter_rows(values_only=True, max_row=120):
                if any(v is not None for v in row):
                    out.append(" | ".join("" if v is None else str(v) for v in row))
        return "\n".join(out)[:60000]
    except Exception as e:
        return f"[could not read xlsx: {e}]"


def run_records(tasks_by_id):
    runs = []
    for job in sorted(JOBS.glob("*")):
        for trial in sorted(p for p in job.glob("*") if p.is_dir()):
            traj = jload(trial / "agent" / "trajectory.json")
            cfg = jload(trial / "config.json", {}) or {}
            res = jload(trial / "result.json", {}) or {}
            if not traj:
                continue
            task_id = trial.name.split("__")[0]
            task = tasks_by_id.get(task_id)
            if not task:
                continue
            model = (cfg.get("agent") or {}).get("model_name", "").split("/")[-1] or job.name.split("__")[-1]
            rep = jload(trial / "verifier" / "grading_report.json")
            reward = None
            try:
                reward = float(read(trial / "verifier" / "reward.txt").strip())
            except ValueError:
                pass
            steps = parse_trajectory(traj)
            fm = traj.get("final_metrics") or {}
            run_id = f"{task_id}__{model}"
            ar = res.get("agent_result") or {}
            exc = res.get("exception_info") or {}
            def secs(k):
                x = res.get(k) or {}
                try:
                    from datetime import datetime
                    return (datetime.fromisoformat(x["finished_at"]) - datetime.fromisoformat(x["started_at"])).total_seconds()
                except Exception:
                    return None
            rec = {
                "id": run_id, "task_id": task_id, "model": model, "agent": "terminus-2", "reward": reward,
                "status": "finished" if res.get("finished_at") else "running",
                "exception": exc.get("exception_type"), "exception_msg": (exc.get("exception_message") or "")[:600],
                "n_steps": len(steps), "prompt_tokens": fm.get("total_prompt_tokens"),
                "completion_tokens": fm.get("total_completion_tokens"), "cached_tokens": fm.get("total_cached_tokens"),
                "agent_secs": secs("agent_execution"), "verifier_secs": secs("verifier"), "env_secs": secs("environment_setup"),
                "started_at": res.get("started_at"),
                "grading": norm_report(rep, task) if rep else None,
                "outputs": read_outputs(trial),
                "system_prompt": next((s.get("message") for s in traj.get("steps", []) if s.get("source") == "user"), ""),
                "steps": steps,
            }
            g = rec["grading"] or {}
            rec["summary"] = {k: rec[k] for k in ("id", "task_id", "model", "reward", "status", "n_steps", "exception",
                                                  "prompt_tokens", "completion_tokens", "agent_secs")}
            rec["summary"].update(all_pass=g.get("all_pass"), critical_failed=g.get("critical_failed"),
                                  n_items=len(g.get("items", [])), n_passed=sum(1 for i in g.get("items", []) if i["passed"]),
                                  n_events=sum(len(s["events"]) for s in steps),
                                  n_asks=sum(1 for s in steps for c in s["calls"] if c["cat"] == "ask"),
                                  n_crm_writes=sum(1 for s in steps for c in s["calls"] if c["cat"] == "crm_write"))
            runs.append(rec)
    return runs


def main():
    (DATA / "runs").mkdir(parents=True, exist_ok=True)
    tasks = [task_record(d) for d in sorted(TASKS.iterdir()) if (d / "task.toml").exists()]
    by_id = {t["id"]: t for t in tasks}
    runs = run_records(by_id)
    for old in (DATA / "runs").glob("*.json"):
        old.unlink()
    for r in runs:
        json.dump(r, open(DATA / "runs" / f"{r['id']}.json", "w"))
    website = json.loads((ROOT / "notes" / "leaderboard.json").read_text()) if (ROOT / "notes" / "leaderboard.json").exists() else None
    index = {"tasks": tasks, "runs": [r["summary"] for r in runs], "leaderboard": website}
    json.dump(index, open(DATA / "index.json", "w"))
    print(f"viewer data: {len(tasks)} tasks, {len(runs)} runs -> {DATA}")


if __name__ == "__main__":
    main()
