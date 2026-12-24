#!/usr/bin/env python3
"""Open every kind of explorer page in Chrome, report script errors, missing files and sideways overflow, save screenshots.
Pages are opened 9 at a time.  cd apex-agents/archipelago/grading && uv run python ../../../apex-agents-pro/tools/check_pages.py <out dir> [base url]"""
import asyncio, json, re, sys
from pathlib import Path
from urllib.parse import quote
from playwright.async_api import async_playwright
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
B = sys.argv[2] if len(sys.argv) > 2 else "http://localhost:8768/"
DATA = Path(__file__).resolve().parent.parent / "viewer/data"
idx = json.loads((DATA / "index.json").read_text())
R = idx["runs"]; r0 = next(r for r in R if r['world'] == '7f3af5ee')
shots = {"home": "#/", "how": "#/how", "results": "#/results", "video": "#/video", "requests": "#/requests", "world": "#/w/perricondia", "task": "#/w/jovanto/" + r0["world"], "checks": f"#/w/{r0['world']}/checks", "file": f"#/w/{r0['world']}/files/HR/EEO/Requesting_Orgs/2026-11-16_Tessaly_Email.pdf", "app": "#/w/corvantis/all/app/slack_mcp/0", "step0": f"#/r/{r0['id']}/0",
         "step_mid": f"#/r/{r0['id']}/{r0['steps']//2}", "step_last": f"#/r/{r0['id']}/{r0['steps']-1}", "result": f"#/r/{r0['id']}/result", "compare": f"#/c/{r0['world']}"}
sweep = []  # every world with one file of each type and every app; every request's files and checks; three views of every run
two = {r["world"] for r in R if r["model"] != idx["models"][0]["id"]}
for c in idx["companies"]:
    C = json.loads((DATA / f"co/{c['slug']}.json").read_text()); at = f"#/w/{c['slug']}"
    kinds = {}
    for f in C["files"]: kinds.setdefault(f.rsplit(".", 1)[-1], f)
    odd = [f"{at}/{t}/file/{quote(f)}" for f, v in C["files"].items() for t in [*v.get("alt", {}), *v.get("only", [])][:1]]  # own versions and extra files
    sweep += [at] + [f"{at}/all/file/{quote(f)}" for f in kinds.values()] + odd + [f"{at}/all/app/{a}/0" for a in c["apps"]]
    for t in c["tasks"]: sweep += [f"{at}/{t}", f"#/w/{t}/checks"] + ([f"#/c/{t}"] if t in two else [])
for r in R: sweep += [f"#/r/{r['id']}/{r['steps'] // 2}", f"#/r/{r['id']}/{r['steps'] - 1}", f"#/r/{r['id']}/result"]
bad = []


async def visit(b, gate, w, h, name):
    async with gate:
        pg = await b.new_page(viewport={"width": w, "height": 900})
        pg.on("pageerror", lambda e: bad.append((w, h, str(e)[:200])))
        pg.on("console", lambda m: bad.append((w, h, m.text[:200])) if m.type == "error" else None)
        pg.on("response", lambda r: bad.append((w, h, f"{r.status} {r.url}")) if r.status >= 400 and "video/" not in r.url else None)
        try:
            await pg.goto(B + h); await pg.wait_for_selector("#app h1, #app .note", timeout=15000); await pg.wait_for_timeout(700 if name else 250)
            t = await pg.inner_text("#app")
            if "That page didn't load" in t: bad.append((w, h, "error page"))
            if "/file/" not in h and "/files/" not in h and "/app/" not in h and "/r/" not in h:
                for x in ("undefined", "NaN", "[object Object]"):
                    if x in t: bad.append((w, h, f"text contains {x}"))
            o = await pg.evaluate("document.documentElement.scrollWidth - innerWidth")
            if o > 1: bad.append((w, h, f"overflows by {o}px"))
            if name: await pg.screenshot(path=out / f"{name}_{w}.png", full_page=name in ("home", "how", "results"))
        except Exception as e: bad.append((w, h, str(e)[:160]))
        await pg.close()


async def clicks(b, w):
    """Use a world the way a visitor would: search, open a hit, go back, pick a request, filter to its evidence, read, step on, return."""
    pg = await b.new_page(viewport={"width": w, "height": 900}); at = lambda: pg.evaluate("location.hash")
    pg.on("pageerror", lambda e: bad.append((w, "clicks", str(e)[:200])))
    def need(ok, what): ok or bad.append((w, "clicks", what))
    await pg.goto(B); await pg.fill("#hq", "speedway"); need(await pg.locator(".wcard").count() == 1, "home search should leave one world")
    await pg.click(".wcard"); await pg.fill("#q", "off-duty"); await pg.wait_for_selector(".hits a"); n = await pg.locator(".hits a").count()
    await pg.click(".hits a >> nth=0"); await pg.wait_for_selector("#doc .dochead"); need("/file/" in await at(), "a hit should open a file")
    await pg.go_back(); await pg.wait_for_selector(".hits a"); need(await pg.locator(".hits a").count() == n, "search lost on the way back")
    await pg.fill("#q", ""); await pg.wait_for_selector(".rooms"); await pg.click(".reqs a >> nth=0"); await pg.wait_for_selector(".evbar"); await pg.check("#only")
    await pg.wait_for_timeout(200); ev = await pg.locator(".rooms li").count(); need(ev == await pg.locator(".rooms li.ev").count() == 3, f"evidence filter shows {ev}")
    await pg.click("#reveal"); need(len(await pg.inner_text("#catch")) > 40, "no catch")
    await pg.click(".rooms li a >> nth=0"); await pg.wait_for_selector("#doc .dochead"); need("Evidence 1 of 3" in await pg.inner_text(".rbar"), "evidence count")
    await pg.wait_for_timeout(400); top = await pg.evaluate("document.querySelector('.rbar').getBoundingClientRect().top"); need(0 <= top < 400, f"opening a file leaves its top at {top}px")
    h = await at(); await pg.keyboard.press("ArrowRight"); await pg.wait_for_timeout(400); need(await at() != h, "arrow key")
    await pg.keyboard.press("Escape"); await pg.wait_for_selector("#only"); need(await pg.is_checked("#only"), "filter lost on the way back")
    await pg.click("#rail .acts .btn >> nth=0"); await pg.wait_for_selector("#rep"); await pg.close()


async def timed(job, what):  # a page that hangs is a problem to report, not a reason to wait for ever
    try: await asyncio.wait_for(job, 240)
    except Exception as e: bad.append((what, f"{type(e).__name__}: {str(e)[:160]}"))


async def main():
    async with async_playwright() as p:
        b, gate = await p.chromium.launch(channel="chrome"), asyncio.Semaphore(9)
        jobs = [(w, h, n) for w in (1360, 390) for n, h in shots.items()] + [(1360, h, None) for h in sweep]
        await asyncio.gather(timed(clicks(b, 1360), "clicks 1360"), timed(clicks(b, 390), "clicks 390"), *(timed(visit(b, gate, *j), j) for j in jobs)); await b.close()
        print(f"checked {len(jobs)} page views")
asyncio.run(main()); print(*bad[:60] or ["no problems"], sep="\n")
