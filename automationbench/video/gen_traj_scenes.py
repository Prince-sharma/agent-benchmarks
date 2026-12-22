#!/usr/bin/env python3
"""Turn walkthroughs.json (narration written by hand from the transcripts) into scenes_traj.json.
Each walkthrough: request slide, trajectory map, chosen turns, checks tab. Run: python3 video/gen_traj_scenes.py"""
import html, json
from pathlib import Path
HERE = Path(__file__).resolve().parent; DATA = HERE.parent / "viewer" / "data"
V = "http://localhost:8767/?focus=1"
NAME = {"glm5.3": "GLM 5.3", "deepseekv4.1-flash-1017": "DeepSeek V4.1 Flash (1017)", "deepseekv4.1-flash-1214": "DeepSeek V4.1 Flash (1214)", "sarvam-105b": "Sarvam 105B"}
HL = """(ts=>{const st=document.querySelector('.step');st?.scrollIntoView({block:'start'});const r=document.querySelector('.reason');if(!r)return;r.style.maxHeight='560px';
let h=r.innerHTML;ts.forEach(t=>{const e=t.replace(/&/g,'&amp;');h=h.replace(e,'<mark style="background:#ffe08a;color:#1d1c1a;font-style:normal;font-weight:600">'+e+'</mark>')});r.innerHTML=h;
const m=r.querySelector('mark');if(m)r.scrollTop=m.offsetTop-r.offsetTop-150})(%s)"""
out = []
for w in json.loads((HERE / "walkthroughs.json").read_text()):
    R = json.loads((DATA / "runs" / f"{w['run']}.json").read_text()); base = f"{V}#/r/{w['run']}"; n = len(R["steps"])
    dom, name = R["task_id"].split("."); title = name.replace("_", " ").capitalize()
    pill = "fail" if R["violations"] or R["aa"] < .5 else "pass"
    out.append({"id": "intro_" + w["run"], "html": f"""<div class="kicker">Replay · {'HR' if dom == 'hr' else dom}</div><h2>{title}</h2>
<div class="box" style="margin-bottom:34px"><div class="lab" style="margin:0 0 12px">{"The request (shortened)" if not w["ask"].startswith("The same") else "This time"}</div><div style="font-size:35px;line-height:1.42">{html.escape(w['ask'])}</div></div>
<div class="row" style="flex-wrap:wrap;gap:14px"><span class="chip" style="font-size:28px">{NAME[R['model']]}</span><span class="chip" style="font-size:28px">{n} turns</span><span class="chip" style="font-size:28px">{R['obj_total']} objectives</span></div>
<div class="foot"><span>AutomationBench v1.5.0.1 · public task · our run on Sarvam's API</span><span></span></div>""", "segments": [{"step": 0, "say": w["intro"]}]})
    segs = [{"url": base, "js": "scrollTo(0,0)", "say": w["overview"]}]
    for k, say in w["steps"].items():
        assert int(k) <= n, (w["run"], k)
        segs.append({"url": f"{base}/s/{int(k)-1}", "js": HL % json.dumps([h] if isinstance(h := w.get("highlight", {}).get(k, []), str) else h), "say": say if say.lower().startswith("in turn") else f"Turn {k}. {say}"})
    segs.append({"url": f"{base}/c", "js": "scrollTo(0,0)", "say": w["outcome"]})
    out.append({"id": "walk_" + w["run"], "url": V, "segments": segs})
(HERE / "scenes_traj.json").write_text(json.dumps(out, indent=1)); print(len(out), "scenes", sum(len(s["segments"]) for s in out), "segments")
