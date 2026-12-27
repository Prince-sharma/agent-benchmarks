#!/usr/bin/env python3
"""Open every page of the built site in Chrome; report script errors, failed requests, sideways overflow and links that don't render.
    cd apex-agents/archipelago/grading && uv run python ../../../site/check_pages.py <out dir> [base url] [width] [part/parts]
    Give a width (1280 or 390) and a part (1/2, 2/2) to run several in parallel."""
import asyncio, os, re, sys
from pathlib import Path
from playwright.async_api import async_playwright
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
B = sys.argv[2] if len(sys.argv) > 2 else "http://localhost:8770/"
D = Path(__file__).resolve().parent.parent / "docs"
WIDTHS = [int(sys.argv[3])] if len(sys.argv) > 3 else [1280, 390]
PART, PARTS = map(int, sys.argv[4].split("/")) if len(sys.argv) > 4 else (1, 1)
pages = ["", "guide/"] + [f"{p.parent.name}/" for p in sorted(D.glob("*/index.html")) if p.parent.name != "guide"] + ["apex-agents-pro/tasks/"]
task_pages = [f"apex-agents-pro/tasks/{p.parent.name}/" for p in sorted((D / "apex-agents-pro/tasks").glob("*/index.html"))]
deep = sorted({B + re.sub(r"^(\.\./)+", "", u) if u.startswith("../") or pg == D / "index.html" else B + f"{pg.parent.name}/" + u
               for pg in [D / "index.html", *D.glob("*/index.html")] for u in re.findall(r'href="([^"]*explorer/[^"]*)"', pg.read_text())})
explorer_views = [B + f"revenuebench/explorer/#/{x}" for x in ("", "tasks", "t/size-pipeline-coverage/rubric", "t/assess-new-hire-ramp/live", "r/settle-account-ownership__glm5.3/g", "cmp/run-discovery-and-demo", "video")] \
    + [B + f"automationbench/explorer/#/{x}" for x in ("tasks", "runs", "video")] + [B + f"apex-agents/explorer/#/{x}" for x in ("", "t/task_0b9134a634c14f24a6c256d034a6c130", "t/task_490216c0e06748fe84c5c0aa59360cba")] \
    + [B + f"apex-agents-pro/explorer/#/{x}" for x in ("", "requests", "how", "results", "video", "w/ostervale-city", "w/ostervale-city/5d06d0fe", "w/corvantis/all/app/slack_mcp/0", "w/5d06d0fe/files/Police/Details/Speedway_Detail_Agreement_2026.pdf", "r/4506fe8f__deepseekv4.1-flash-1214/8", "r/ca85af4a__deepseekv4.1-flash-1214/result", "c/7f3af5ee")]
bad = []


async def visit(b, gate, w, u):
    async with gate:
        pg = await b.new_page(viewport={"width": w, "height": 860}, reduced_motion="reduce")
        pg.on("pageerror", lambda e: bad.append((w, u, str(e)[:200])))
        pg.on("response", lambda r: bad.append((w, u, f"{r.status} {r.url}")) if r.status >= 400 else None)
        await pg.goto(u, wait_until="networkidle" if "explorer" in u else "load"); await pg.wait_for_timeout(700 if "explorer" in u else 250)  # explorers draw themselves after loading
        t = await pg.inner_text("body")
        for x in ("undefined", "NaN", "[object Object]", "{{"):
            if x in t and "explorer" not in u: bad.append((w, u, f"text contains {x}"))
        if len(t) < 300 and not u.endswith("#/video"): bad.append((w, u, "nearly empty"))
        o = await pg.evaluate("document.documentElement.scrollWidth - innerWidth")
        if o > 1: bad.append((w, u, f"overflows by {o}px"))
        n = re.sub(r"[^a-z0-9]+", "_", u[len(B):].lower()).strip("_") or "home"
        await pg.screenshot(path=out / f"{n}_{w}.png", full_page="explorer" not in u)
        await pg.close()


async def timed(b, gate, w, u):  # a page that hangs is a problem to report, not a reason to wait for ever
    try: await asyncio.wait_for(visit(b, gate, w, u), 240)
    except Exception as e: bad.append((w, u, f"{type(e).__name__}: {str(e)[:160]}"))


async def main():
    async with async_playwright() as p:
        b, gate = await p.chromium.launch(channel="chrome"), asyncio.Semaphore(6)
        todo = [(w, u) for w in WIDTHS for u in [B + x for x in pages + task_pages] + (deep + explorer_views if w == 1280 else explorer_views)][PART - 1::PARTS]
        await asyncio.gather(*(timed(b, gate, w, u) for w, u in todo))
        print(f"part {PART} of {PARTS}: {len(todo)} pages checked at {WIDTHS}"); print(*bad or ["no problems"], sep="\n", flush=True)
        try: await asyncio.wait_for(b.close(), 10)  # Chrome sometimes never answers this
        except asyncio.TimeoutError: pass
        os._exit(bool(bad))

asyncio.run(main())
