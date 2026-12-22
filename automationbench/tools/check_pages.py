#!/usr/bin/env python3
"""Open every kind of explorer page in Chrome, report script errors and sideways overflow, save screenshots.
Run: cd apex-agents/archipelago/grading && uv run python ../../../automationbench/tools/check_pages.py <out dir>"""
import json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
B = "http://localhost:8767/"
idx = json.loads((Path(__file__).resolve().parent.parent / "viewer/data/index.json").read_text())
T = "sales.calendly_buffer_enforcement"; R = T + "__glm5.3"
shots = {"home": "#/", "tasks": "#/tasks", "task": f"#/t/{T}", "world": f"#/t/{T}/world", "checks": f"#/t/{T}/checks", "runs": "#/runs", "run": f"#/r/{R}",
         "step": f"#/r/{R}/s/13", "changed": f"#/r/{R}/w", "verdicts": f"#/r/{R}/c", "compare": f"#/cmp/{T}", "sheet": "#/t/hr.offer_approval_chain/world~google_sheets", "video": "#/video"}
sweep = [f"#/t/{t['id']}/{x}" for t in idx["tasks"] for x in ("brief", "checks")] + [f"#/t/{t['id']}/world~{a}" for t in idx["tasks"] for a in t["apps"]] + [f"#/cmp/{t['id']}" for t in idx["tasks"]] + [f"#/r/{r['id']}{x}" for r in idx["runs"] for x in ("", "/w", "/c")]
problems = []
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    for w in (1280, 390):
        pg = b.new_page(viewport={"width": w, "height": 860}); cur = [""]
        pg.on("pageerror", lambda e: problems.append((w, cur[0], str(e)[:200])))
        pg.goto(B); pg.wait_for_selector("#hdrstat:not(:empty)", state="attached")
        for name, h in {**shots, **({s: s for s in sweep} if w == 1280 else {})}.items():
            cur[0] = h
            pg.evaluate("h => { document.querySelector('#app').innerHTML=''; location.hash = h + (location.hash===h?'?':'') }", h)
            try: pg.wait_for_selector("#app .wrap h1", timeout=8000)
            except Exception: problems.append((w, h, "did not render")); continue
            t = pg.inner_text("#app")
            for bad in ("undefined", "NaN", "[object Object]"):
                if bad in t: problems.append((w, h, f"text contains {bad}"))
            o = pg.evaluate("document.documentElement.scrollWidth - innerWidth")
            if o > 1: problems.append((w, h, f"overflows by {o}px"))
            if name in shots:
                pg.wait_for_timeout(250); pg.screenshot(path=out / f"{name}_{w}.png", full_page=name in ("home", "runs"))
    b.close()
print(f"checked {len(shots)*2 + len(sweep)} page views"); print(*problems[:60] or ["no problems"], sep="\n")
