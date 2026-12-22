#!/usr/bin/env python3
"""
Generate video/scenes_traj.json: walkthrough scenes for selected RevenueBench runs.

For each run: an intro slide (task + model + score), the trajectory map, one viewer capture per selected
step (focus mode), then the grading tab. Narration is drafted by GLM 5.3 (Sarvam API) from the real step
data and saved, so it can be reviewed/edited before rendering (cache: build/narration/<run>.json).

Run: python3 video/gen_traj_scenes.py RUN_ID[@1,5,9] ...   (optional @list = 1-based turns to narrate)
"""

import html
import json
import sys
from pathlib import Path

import httpx

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "viewer" / "data"
VIEWER = "http://localhost:8766/?focus=1"
MAX_STEPS = 7
ROLE = {"sales-ae": "Sales AE", "sales-manager": "Sales manager", "revops": "RevOps", "sdr-bdr": "SDR / BDR"}
FAM = {"live": "Live workflow", "crm": "CRM audit", "docs": "Documents only"}
NAME = {"glm5.3": "GLM 5.3", "deepseekv4.1-flash-1017": "DeepSeek V4.1 Flash"}


def key():
    for line in open(ROOT.parent / ".env"):
        if line.startswith("sarvam_token_factory="):
            return line.split("=", 1)[1].strip()


def llm(prompt, tries=3):
    last = None
    for _ in range(tries):
        try:
            r = httpx.post("https://api.sarvam.ai/v2/chat/completions", timeout=600,
                           headers={"Authorization": f"Bearer {key()}"},
                           json={"model": "glm5.3", "messages": [{"role": "user", "content": prompt}],
                                 "max_tokens": 16000, "reasoning_effort": "low"})
            r.raise_for_status()
            txt = r.json()["choices"][0]["message"]["content"].strip()
            obj, _ = json.JSONDecoder().raw_decode(txt[txt.index("{"):])
            for k in ("intro", "overview", "steps", "outcome"):
                assert k in obj, f"missing {k}"
            return obj
        except Exception as e:
            last = e
            print("  retrying narration:", str(e)[:160])
    raise last


def pick_steps(steps):
    n = len(steps)
    if n <= MAX_STEPS:
        return list(range(n))
    must = {0, n - 1} | {i for i, s in enumerate(steps) if s["events"]}
    must |= {next((i for i, s in enumerate(steps) if any(c["cat"] in ("write", "crm_write") for c in s["calls"])), 0)}
    score = {i: len(s["reasoning"]) / 50 + 400 * sum(c["cat"] in ("ask", "crm_write", "write") for c in s["calls"])
             for i, s in enumerate(steps) if i not in must}
    rest = sorted(score, key=score.get, reverse=True)[: max(0, MAX_STEPS - len(must))]
    return sorted(must | set(rest))[: MAX_STEPS + 3]


def main():
    index = json.load(open(DATA / "index.json"))
    tasks = {t["id"]: t for t in index["tasks"]}
    out = []
    for arg in sys.argv[1:]:
        run_id, _, pick = arg.partition("@")
        R = json.load(open(DATA / "runs" / f"{run_id}.json"))
        t = tasks[R["task_id"]]
        idx = [int(x) - 1 for x in pick.split(",")] if pick else pick_steps(R["steps"])
        g = R.get("grading") or {}
        items = g.get("items", [])
        failed = [{"id": i["id"], "critical": i["critical"], "text": i["text"][:220], "why": (i.get("evidence") or "")[:220]}
                  for i in items if not i["passed"]][:14]
        compact = [{"step": i + 1, "reasoning": s["reasoning"][:1400], "analysis": s["analysis"][:500], "plan": s["plan"][:400],
                    "commands": [c["keys"][:300] for c in s["calls"]][:4], "late_message": s["events"],
                    "output": s["obs"][-700:]} for i, s in enumerate(R["steps"]) if i in idx]
        prompt = f"""You are writing voice-over narration for an explainer video that replays an AI agent's run on RevenueBench, a benchmark of B2B sales work.
Task "{t['id']}" (role {ROLE[t['role']]}, {FAM[t['family']]}). The manager's request: {t['instruction']}
Task author's notes on the scenario and its traps (not shown to the agent): {t['readme'][:2500]}
Model: {NAME.get(R['model'], R['model'])}. Total turns: {len(R['steps'])}. Late messages delivered: {sum(len(s['events']) for s in R['steps'])} of {len(t['events'])}.
Score: {R['reward']} (weighted share of rubric items passed; critical failures: {g.get('critical_failed')}). Items passed: {sum(i['passed'] for i in items)} of {len(items)}.
Failed items: {json.dumps(failed)}
Files produced: {[f['path'] for f in R['outputs']]}
Selected turns: {json.dumps(compact)}

Write JSON only, no markdown:
{{"intro": "2 sentences introducing the task in plain words and which model we are watching",
  "overview": "1-2 sentences on the run at a glance as the viewer looks at the coloured trajectory map (turns, what kinds of actions, outcome)",
  "steps": {{"<turn number>": "1-2 sentences, max 40 words, what the agent does in this turn and why, naming the actual file, CRM command, person or late message"}},
  "outcome": "3 sentences: the score, what it got right, and the most important things it missed (tie them to the task's traps), in plain words"}}
Style: spoken English for text to speech; no markdown, no symbols like slashes, underscores or brackets; say file names in plain words; numbers spelled naturally; say "the agent", never "I"."""
        cache = HERE / "build" / "narration" / f"{run_id}.json"
        cache.parent.mkdir(parents=True, exist_ok=True)
        src = f"{R.get('started_at')}|{R.get('reward')}|{pick}"
        if cache.exists() and json.load(open(cache)).get("_src") == src:
            nar = json.load(open(cache))
        else:
            nar = llm(prompt)
            nar["_src"] = src
            json.dump(nar, open(cache, "w"), indent=1)
        base = f"#/r/{run_id}"
        sc = R["reward"] or 0
        pill = "pass" if sc >= 0.999 else "fail"
        intro_html = f"""<div class="kicker">Trajectory walkthrough · {ROLE[t['role']]} · {FAM[t['family']]}</div>
<h2 style="margin-bottom:30px">{html.escape(t['id'])}</h2>
<div class="box" style="margin-bottom:30px"><div class="lab" style="margin:0 0 12px">The manager's request</div>
<div style="font-size:33px;line-height:1.4">{html.escape(t['instruction'][:520])}</div></div>
<div class="row" data-step="1" style="flex-wrap:wrap;gap:14px"><span class="chip" style="font-size:28px">Agent: {html.escape(NAME.get(R['model'], R['model']))}</span>
<span class="chip" style="font-size:28px">{len(R['steps'])} turns</span>
<span class="chip" style="font-size:28px">{len(items)} graded items</span>
<span class="pill {pill}" style="font-size:28px;padding:10px 18px">score {sc:.2f}</span></div>
<div class="foot"><span>RevenueBench · local run · Harbor + terminus-2 · Sarvam API</span><span></span></div>"""
        out.append({"id": f"intro_{run_id}", "html": intro_html, "segments": [{"step": 1, "say": nar["intro"]}]})
        segs = [{"url": f"{VIEWER}{base}", "js": "window.scrollTo(0,0)", "say": nar["overview"]}]
        for i in idx:
            say = nar["steps"].get(str(i + 1))
            if say:
                segs.append({"url": f"{VIEWER}{base}/s/{i}", "js": "document.querySelector('.step')?.scrollIntoView({block:'start'})",
                             "say": f"Turn {i + 1}. {say}"})
        segs.append({"url": f"{VIEWER}{base}/g", "js": "document.querySelector('.verdict .fail')?.closest('.verdict')?.scrollIntoView({block:'center'})",
                     "say": nar["outcome"]})
        out.append({"id": f"walk_{run_id}", "url": VIEWER, "segments": segs})
        print(f"{run_id}: {len(segs)} viewer segments")
    json.dump(out, open(HERE / "scenes_traj.json", "w"), indent=1)


if __name__ == "__main__":
    main()
