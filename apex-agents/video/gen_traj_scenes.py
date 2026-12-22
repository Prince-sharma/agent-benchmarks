#!/usr/bin/env python3
"""
Generate video/scenes_traj.json: walkthrough scenes for selected runs.

For each run: an intro slide (task + model), then one viewer capture per trajectory step
(focus mode, step k scrolled into view), then the outcome (answer + judge verdicts).
Narration is drafted by an LLM (Sarvam-hosted GLM 5.3) from the real step data, then
saved as JSON so it can be reviewed/edited before rendering.

Run: cd archipelago/agents && uv run python ../../video/gen_traj_scenes.py RUN_ID [RUN_ID ...]
"""

import html
import json
import sys
from pathlib import Path

import httpx

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "viewer" / "data"
VIEWER = "http://localhost:8765/?focus=1"
MAX_STEPS = 9  # long runs: narrate the most informative steps only


def key():
    for line in open(ROOT.parent / ".env"):
        if line.startswith("sarvam_token_factory="):
            return line.split("=", 1)[1].strip()


def llm(prompt, tries=3):
    last = None
    for _ in range(tries):
        try:
            return _llm(prompt)
        except Exception as e:  # malformed JSON or transient API error -> retry
            last = e
            print("  retrying narration:", str(e)[:120])
    raise last


def _llm(prompt):
    r = httpx.post("https://api.sarvam.ai/v2/chat/completions", timeout=300,
                   headers={"Authorization": f"Bearer {key()}"},
                   json={"model": "glm5.3", "messages": [{"role": "user", "content": prompt}],
                         "max_tokens": 12000, "reasoning_effort": "low"})
    r.raise_for_status()
    txt = r.json()["choices"][0]["message"]["content"].strip()
    txt = txt[txt.index("{"):]
    obj, _ = json.JSONDecoder().raw_decode(txt)  # ignore anything after the JSON object
    for k in ("intro", "overview", "steps", "outcome"):
        assert k in obj, f"missing {k}"
    return obj


def pick_steps(steps):
    if len(steps) <= MAX_STEPS:
        return list(range(len(steps)))
    # always first two + last, then the steps with the most reasoning / real (non-meta) tool use
    must = {0, 1, len(steps) - 1}
    score = {i: len(s["reasoning"]) + 800 * sum(c["cat"] not in ("meta", "plan") for c in s["calls"])
             for i, s in enumerate(steps) if i not in must}
    rest = sorted(score, key=score.get, reverse=True)[: MAX_STEPS - len(must)]
    return sorted(must | set(rest))


def main():
    index = json.load(open(DATA / "index.json"))
    tasks = {t["task_id"]: t for t in index["tasks"]}
    worlds = {w["world_id"]: w for w in index["worlds"]}
    out = []
    for run_id in sys.argv[1:]:
        R = json.load(open(DATA / "runs" / f"{run_id}.json"))
        t = tasks[R["task_id"]]
        w = worlds[t["world_id"]]
        idx = pick_steps(R["steps"])
        compact = [{"step": i + 1, "reasoning": s["reasoning"][:1500], "message": s["text"][:600],
                    "tool_calls": [{"name": c["name"], "args": json.dumps(c["args"])[:400],
                                    "result": (c.get("result") or "")[:700]} for c in s["calls"]]}
                   for i, s in enumerate(R["steps"]) if i in idx]
        prompt = f"""You are writing voice-over narration for an explainer video that replays an AI agent's trajectory on the APEX-Agents benchmark.
Task (domain {t['domain']}, {w['world_name']}): {t['prompt']}
Model: {R['model']}. Rubric: {json.dumps(t['rubric'])}. Gold answer: {t['gold_response'][:800]}
Final status: {R['status']}, judge score: {R['score']}. Total steps: {len(R['steps'])}. Final answer: {(R['final_answer'] or '')[:800]}
Judge verdicts: {json.dumps([{'criteria': v['criteria'], 'score': v['score']} for v in R['verdicts']])[:1500]}
Steps shown (subset of all steps): {json.dumps(compact)}

Write JSON only, no markdown:
{{"intro": "2 sentences introducing the task and model for a viewer",
  "overview": "1-2 sentences on the run at a glance (steps, tool calls, outcome) as they look at the trajectory map",
  "steps": {{"<step number>": "1-2 sentences, max 40 words, explaining what the agent does at this step and WHY, referencing the actual file or tool"}},
  "outcome": "2-3 sentences: the final answer vs the gold answer and the judge's verdict; note anything interesting about the agent's behaviour"}}
Style: spoken English for text-to-speech; no markdown, no symbols like slashes, underscores or brackets; say tool names in plain words (e.g. "the docs tool"); numbers spelled naturally."""
        cache = HERE / "build" / "narration" / f"{run_id}.json"
        cache.parent.mkdir(parents=True, exist_ok=True)
        if cache.exists() and json.load(open(cache)).get("_src") == R.get("started_at"):
            nar = json.load(open(cache))
        else:
            nar = llm(prompt)
            nar["_src"] = R.get("started_at")
            json.dump(nar, open(cache, "w"), indent=1)
        base = f"#/w/{t['world_id']}/t/{t['task_id']}/r/{run_id}"
        status_pill = "pass" if (R["score"] or 0) >= 0.999 else "fail"
        intro_html = f"""<div class="kicker">Trajectory walkthrough · {html.escape(t['domain'])} · {html.escape(w['world_name'])}</div>
<h2 style="margin-bottom:30px">Task #{t['i']} · {html.escape(t['task_name'])}</h2>
<div class="box" style="margin-bottom:30px"><div class="lab" style="margin:0 0 12px">Prompt</div>
<div style="font-size:36px;line-height:1.4">{html.escape(t['prompt'][:600])}</div></div>
<div class="row" data-step="1"><span class="chip" style="font-size:28px">Agent: {html.escape(R['model'])}</span>
<span class="chip" style="font-size:28px">{len(R['steps'])} steps</span>
<span class="chip" style="font-size:28px">{len(t['rubric'])} rubric criteria</span>
<span class="pill {status_pill}" style="font-size:28px;padding:10px 18px">score {round((R['score'] or 0)*100)}%</span></div>
<div class="foot"><span>APEX-Agents · local run via Sarvam API</span><span></span></div>"""
        out.append({"id": f"intro_{run_id}", "html": intro_html,
                    "segments": [{"step": 1, "say": nar["intro"]}]})
        segs = [{"js": f"location.hash='{base}/s/0'; window.scrollTo(0,0); document.querySelector('#detail').scrollTop=0",
                 "say": nar["overview"]}]
        for i in idx:
            say = nar["steps"].get(str(i + 1))
            if not say:
                continue
            segs.append({"js": f"location.hash='{base}/s/{i}'; setTimeout(()=>document.querySelector('.timeline').scrollIntoView({{block:'start'}}),300)",
                         "say": f"Step {i + 1}. {say}"})
        segs.append({"js": f"location.hash='{base}/s/{len(R['steps']) - 1}'; setTimeout(()=>document.querySelector('.answer').scrollIntoView({{block:'start'}}),300)",
                     "say": nar["outcome"]})
        out.append({"id": f"walk_{run_id}", "url": VIEWER, "segments": segs})
        print(f"{run_id}: {len(segs)} viewer segments")
    json.dump(out, open(HERE / "scenes_traj.json", "w"), indent=1)


if __name__ == "__main__":
    main()
