#!/usr/bin/env python3
"""Turn walkthroughs.json (narration written by hand from the transcripts) into scenes_traj.json.
Each walkthrough: request slide, chosen turns in the replay, result page. Fails if a highlighted quote isn't in that turn.
Run: python3 video/gen_traj_scenes.py"""
import html, json
from pathlib import Path
HERE = Path(__file__).resolve().parent; DATA = HERE.parent / "viewer" / "data"
V = "http://localhost:8768/?focus=1"
MODELS = {m["id"]: m["name"] for m in json.loads((DATA / "index.json").read_text())["models"]}
# show the whole thought and mark the exact sentence
HL = """(ts=>{const m=document.querySelector('#more');if(m)m.click();const r=document.querySelector('#note .think');if(!r)return;let h=r.innerHTML;
ts.forEach(t=>{const e=t.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');h=h.replace(e,'<mark style="background:#fdf1d3;color:inherit;font-weight:700;padding:2px 0">'+e+'</mark>')});
r.innerHTML=h;r.style.maxHeight='720px';r.style.overflow='auto';const k=r.querySelector('mark');if(k)r.scrollTop=k.offsetTop-r.offsetTop-140;scrollTo(0,0)})(%s)"""
out = []
for w in json.loads((HERE / "walkthroughs.json").read_text()):
    R = json.loads((DATA / "runs" / f"{w['run']}.json").read_text()); W = json.loads((DATA / "worlds" / f"{R['world']}.json").read_text()); base = f"{V}#/r/{w['run']}"
    out.append({"id": "intro_" + w["run"], "html": f"""<h2>{html.escape(W['title'])}</h2><div class="quote">{html.escape(w['ask'])}</div>
<p class="lead" style="margin-top:56px">{html.escape(W['company'])}. {len(W['files'])} files.<br>{MODELS[R['model']]}, {len(R['steps'])} turns.</p><div class="foot">APEX-Agents-Pro, {html.escape(W['domain'])}. Our run on Sarvam's API.</div>""", "segments": [{"step": 0, "say": x} for x in w["intro"]]})
    segs = []
    for t in w["turns"]:
        s = R["steps"][t["turn"] - 1]
        for q in t.get("mark", []): assert q in s["think"].strip(), (w["run"], t["turn"], q)
        segs.append({"url": f"{base}/{t['turn'] - 1}", "js": HL % json.dumps(t.get("mark", [])), "say": t["say"]})
    segs.append({"url": f"{base}/result", "js": "scrollTo(0,0)", "say": w["outcome"]})
    if w.get("check"):
        n = next(i for i, c in enumerate(W["rubric"]) if w["check"] in c["text"])
        segs.append({"url": f"{base}/result", "js": f"(()=>{{const d=document.querySelectorAll('#chks details')[{n}];d.open=true;d.scrollIntoView({{block:'center'}})}})()", "say": w["check_say"]})
    out.append({"id": "walk_" + w["run"], "url": V, "segments": segs})
(HERE / "scenes_traj.json").write_text(json.dumps(out, indent=1, ensure_ascii=False)); print(len(out), "scenes", sum(len(s["segments"]) for s in out), "segments")
