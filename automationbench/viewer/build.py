#!/usr/bin/env python3
"""
Collect the 30 public AutomationBench tasks + our runs (runs/<model>/r<N>.json) into viewer/data/:
  index.json            task cards, run summaries, per-model averages, official leaderboards
  tasks/<task>.json     prompt, every check in plain English, the seeded business data
  runs/<run id>.json    turn-by-turn trajectory, what the agent changed, per-check verdicts

Needs the AutomationBench env:  cd AutomationBench && uv run python ../viewer/build.py
"""
import base64
import email
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from automationbench.domains import PUBLIC_DOMAINS, get_combined_dataset
from automationbench.rubric.registry import AssertionRegistry
from describe import app_of, describe
from scoring import kinds, new_world, score, task_info

DATA = Path(__file__).resolve().parent / "data"
PRICES = json.loads((ROOT / "notes" / "prices_inr.json").read_text())  # INR per 1M tokens: input, cached, output

HOSTS = [("gmail", "gmail"), ("sheets", "google_sheets"), ("drive", "google_drive"), ("calendar", "google_calendar"),
         ("slack", "slack"), ("salesforce", "salesforce"), ("hubapi", "hubspot"), ("calendly", "calendly"), ("docusign", "docusign"),
         ("trello", "trello"), ("monday", "monday"), ("canva", "canva"), ("asana", "asana"), ("helpscout", "helpscout"),
         ("freshdesk", "freshdesk"), ("zendesk", "zendesk"), ("reamaze", "reamaze"), ("hiver", "hiver"), ("gorgias", "gorgias"),
         ("xero", "xero"), ("intuit", "quickbooks"), ("wave", "wave"), ("notion", "notion"), ("twitter", "twitter"), ("zoom", "zoom"),
         ("linkedin", "linkedin"), ("openai", "chatgpt"), ("atlassian.net/wiki", "confluence"), ("confluence", "confluence"),
         ("atlassian", "jira"), ("buffer", "buffer"), ("airtable", "airtable"), ("intercom", "intercom")]


def app_from_url(url):
    u = url.lower()
    if "googleapis.com" in u:
        for k, v in (("/gmail", "gmail"), ("gmail.", "gmail"), ("sheets", "google_sheets"), ("/drive", "google_drive"), ("calendar", "google_calendar")):
            if k in u:
                return v
    return next((v for k, v in HOSTS if k in u), "other")


def b64(s):
    try:
        return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4)).decode("utf-8", "replace")
    except Exception:
        return None


def decode_mail(body):
    """Gmail sends arrive base64-encoded: return {to, cc, subject, text} so people can read them."""
    if not isinstance(body, dict):
        return None
    msg = body.get("message") if isinstance(body.get("message"), dict) else body
    raw = msg.get("raw")
    if raw:
        txt = b64(raw)
        if txt is None:
            return None
        m = email.message_from_string(txt)
        parts = [p for p in m.walk() if not p.is_multipart()]
        payload = "\n".join((p.get_payload(decode=True) or b"").decode("utf-8", "replace") if p.get("Content-Transfer-Encoding") else str(p.get_payload()) for p in parts)
        return {"to": m.get("To"), "cc": m.get("Cc"), "subject": str(email.header.make_header(email.header.decode_header(m.get("Subject") or ""))), "text": payload}
    p = msg.get("payload")
    if isinstance(p, dict):
        h = {x.get("name", "").lower(): x.get("value") for x in p.get("headers", []) if isinstance(x, dict)}
        data = (p.get("body") or {}).get("data") or next(((q.get("body") or {}).get("data") for q in p.get("parts", []) if isinstance(q, dict)), "") or ""
        return {"to": h.get("to"), "cc": h.get("cc"), "subject": h.get("subject"), "text": b64(data) or data}
    if msg.get("to"):
        return {"to": str(msg.get("to")), "cc": msg.get("cc"), "subject": msg.get("subject"), "text": str(msg.get("body") or msg.get("text") or "")}
    return None


READ_POST = re.compile(r"(/query|/search|batchGet|search\.|\.list|\.history|\.info|:search|getByDataFilter)", re.I)


def is_error(out):
    try:
        d = json.loads(out)
    except Exception:
        return out.lower().startswith("error")
    if not isinstance(d, dict):
        return False
    return bool(d.get("error")) and d.get("error") is not False or d.get("ok") is False or bool(d.get("errors")) or d.get("success") is False


def parse_call(raw, out):
    c = json.loads(raw) if isinstance(raw, str) else raw
    name = c.get("name") or (c.get("function") or {}).get("name")
    args = c.get("arguments") or (c.get("function") or {}).get("arguments") or "{}"
    try:
        a = json.loads(args) if isinstance(args, str) else args
    except Exception:
        a = {"_unparsed": args}
    a = a if isinstance(a, dict) else {"_unparsed": args}
    r = {"id": c.get("id"), "tool": name, "err": is_error(out), "out": out[:14000], "out_len": len(out)}
    if name == "api_search":
        r.update(cat="search", query=a.get("query"), top_k=a.get("top_k"))
    elif name == "api_fetch":
        method, url, body = str(a.get("method", "GET")).upper(), str(a.get("url", "")), a.get("body")
        if isinstance(body, str):
            try:
                body = json.loads(body)
            except Exception:
                pass
        app = app_from_url(url)
        r.update(method=method, url=url, params=a.get("params") or None, body=body or None, app=app)
        gql = body.get("query") if isinstance(body, dict) and isinstance(body.get("query"), str) else ""
        read = method == "GET" or (READ_POST.search(url) and "chat." not in url) or (gql and "mutation" not in gql)
        if read:
            r["cat"] = "read"
        elif app == "gmail" and "/send" in url:
            r["cat"], r["mail"] = "email", decode_mail(body)
        elif app == "slack" and "chat.postMessage" in url:
            r["cat"] = "slack"
        elif app == "slack" and "conversations.open" in url:
            r["cat"] = "read"
        else:
            r["cat"] = "write"
    elif name == "base64_encode":
        r.update(cat="util", text=a.get("text"))
    else:
        r.update(cat="util", args=a or None)
    return r


ORDER = ("write", "email", "slack", "read", "search", "util")


def steps_of(messages):
    outs = {m.get("tool_call_id"): m.get("content") if isinstance(m.get("content"), str) else json.dumps(m.get("content"))
            for m in messages if m.get("role") == "tool"}
    steps = []
    for m in messages:
        if m.get("role") != "assistant":
            continue
        calls = []
        for raw in m.get("tool_calls") or []:
            cid = (json.loads(raw) if isinstance(raw, str) else raw).get("id")
            calls.append(parse_call(raw, outs.get(cid) or ""))
        cats = {c["cat"] for c in calls}
        text = m.get("content") if isinstance(m.get("content"), str) else json.dumps(m.get("content") or "")
        steps.append({"reasoning": m.get("reasoning_content") or "", "text": (text or "").strip(), "calls": calls,
                      "cat": next((k for k in ORDER if k in cats), "done"), "errs": sum(c["err"] for c in calls)})
    return steps


def main():
    for d in ("runs", "tasks"):
        (DATA / d).mkdir(parents=True, exist_ok=True)
        for f in (DATA / d).glob("*.json"):
            f.unlink()
    tasks, meta = [], {}
    for row in get_combined_dataset(PUBLIC_DOMAINS):
        i = task_info(row)
        name, k = i["task_name"], kinds(i)
        checks = [{"n": n + 1, "kind": kd, "type": a["type"], "app": app_of(a["type"]), "text": describe(a),
                   "negative": AssertionRegistry.is_negative(a["type"]), "params": {x: y for x, y in a.items() if x != "type"}}
                  for n, (a, kd) in enumerate(zip(i["assertions"], k))]
        st = i["initial_state"]
        apps = [s for s in st if s != "meta"]
        t = {"id": name, "domain": name.split(".")[0], "title": name.split(".")[1].replace("_", " "), "prompt": row["prompt"][-1]["content"],
             "now": st["meta"].get("current_time"), "apps": apps, "n_obj": k.count("objective"), "n_guard": k.count("guardrail"),
             "state_kb": round(len(json.dumps(st)) / 1024, 1), "n_emails": len((st.get("gmail") or {}).get("messages", []))}
        tasks.append(t)
        meta[name] = (i, k, checks)
        json.dump({**t, "system": row["prompt"][0]["content"], "checks": checks, "state": {a: st[a] for a in apps}},
                  open(DATA / "tasks" / f"{name}.json", "w"))
    runs, bad = [], []
    for f in sorted((ROOT / "runs").glob("*/r[0-9]*.json")):
        if "telemetry" in f.name:
            continue
        model, rep = f.parent.name, int(re.match(r"r(\d+)", f.stem).group(1))
        export = json.load(open(f))
        for t in export["tasks"]:
            i, k, checks = meta[t["name"]]
            res = t["assertion_results"]
            if [r["type"] for r in res] != [a["type"] for a in i["assertions"]]:
                bad.append((model, rep, t["name"], "no verdicts" if not res else "check list differs"))
                res = [{"passed": kd == "guardrail"} for kd in k]
            passed = [bool(r["passed"]) for r in res]
            sc = score(k, passed)
            if abs(sc["partial_credit"] - t["score"]) > 1e-9:
                bad.append((model, rep, t["name"], f"partial credit {sc['partial_credit']:.3f} != harness {t['score']:.3f}"))
            steps = steps_of(t["messages"])
            pi, pc, po = PRICES[model]
            rid = f"{t['name']}__{model}" + (f"__r{rep}" if rep > 1 else "")
            s = {"id": rid, "task_id": t["name"], "model": model, "rep": rep, **sc, "n_steps": len(steps),
                 "n_calls": sum(len(x["calls"]) for x in steps), "n_errs": sum(x["errs"] for x in steps),
                 "n_writes": sum(c["cat"] in ("write", "email", "slack") for x in steps for c in x["calls"]),
                 "in_tok": t["input_tokens"], "cached_tok": t["cached_input_tokens"], "out_tok": t["output_tokens"],
                 "secs": t["model_time_s"], "stop": (t.get("stop_reasons") or [None])[-1],
                 "hit_cap": len(steps) >= 50 and bool(steps[-1]["calls"]),
                 "inr": (t["uncached_input_tokens"] * pi + t["cached_input_tokens"] * pc + t["output_tokens"] * po) / 1e6}
            runs.append(s)
            json.dump({**s, "steps": steps, "passed": passed}, open(DATA / "runs" / f"{rid}.json", "w"))
    models = []
    for m in PRICES:
        rs = [r for r in runs if r["model"] == m]
        if not rs:
            continue
        avg = lambda key, xs=rs: sum(float(r[key]) for r in xs) / len(xs)
        nv = sum(r["violations"] for r in rs)
        models.append({"model": m, "n": len(rs), "reps": len({r["rep"] for r in rs}), "aa": avg("aa"), "objectives": avg("objectives"), "strict": avg("strict"),
                       "partial_credit": avg("partial_credit"), "violations": avg("violations"), "viol_tasks": sum(r["violations"] > 0 for r in rs),
                       "obj_per_violation": sum(r["obj_passed"] for r in rs) / nv if nv else None,
                       "turns": avg("n_steps"), "calls": avg("n_calls"), "errs": avg("n_errs"), "secs": avg("secs"), "inr": avg("inr"),
                       "in_tok": avg("in_tok"), "out_tok": avg("out_tok"), "hit_cap": sum(r["hit_cap"] for r in rs),
                       "by_domain": {d: {key: avg(key, x) for key in ("aa", "objectives", "violations")} for d in PUBLIC_DOMAINS
                                     if (x := [r for r in rs if r["task_id"].startswith(d + ".")])}})
    models.sort(key=lambda x: -x["aa"])
    json.dump({"tasks": tasks, "runs": runs, "models": models, "leaderboard": json.loads((ROOT / "notes" / "leaderboard.json").read_text())},
              open(DATA / "index.json", "w"))
    print(f"viewer data: {len(tasks)} tasks, {len(runs)} runs -> {DATA}")
    for m in models:
        print(f"  {m['model']:26} n={m['n']} AA {m['aa']:.3f}  objectives {m['objectives']:.3f}  strict {m['strict']:.3f}  viol/task {m['violations']:.2f}  turns {m['turns']:.1f}  calls {m['calls']:.1f}  INR/task {m['inr']:.2f}")
    if bad:
        print("PROBLEMS:", *bad, sep="\n  ")


if __name__ == "__main__":
    main()
