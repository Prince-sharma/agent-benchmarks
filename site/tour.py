#!/usr/bin/env python3
"""Record the landing page's GIF from the real explorer: one APEX-Agents-Pro job, from the company to the mark.
Serve docs/ on 8770 first, then:
    cd apex-agents/archipelago/grading && uv run python ../../../site/tour.py [wide|small]
Writes site/assets/tour{,-small}.gif and a still of each. Every quote is looked up in the page, so a wrong one stops the script."""
import asyncio, json, shutil, subprocess, sys, tempfile
from pathlib import Path
from playwright.async_api import async_playwright

ASSETS = Path(__file__).resolve().parent / "assets"
BASE, X = "http://localhost:8770/", "apex-agents-pro/explorer/?focus=1#/"
CITY, RUN = "w/ostervale-city", "r/5d06d0fe__deepseekv4.1-flash-1214"
STEPS = ["The world", "The request", "The files", "The run", "The marking"]
SIZES = {"wide": dict(w=1120, h=730, dpr=1, bar=112, zoom=1.0, name="tour"), "small": dict(w=390, h=640, dpr=1.5, bar=134, zoom=.86, name="tour-small")}

SHELL = """<!doctype html><meta charset=utf-8>
<link href="https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible:wght@400;700&family=Bricolage+Grotesque:opsz,wght@12..96,700&display=block" rel=stylesheet>
<style>*{box-sizing:border-box}body{margin:0;overflow:hidden;background:#fff;color:#152238;font-family:"Atkinson Hyperlegible"}
#bar{height:%(bar)dpx;background:#152238;color:#fff;padding:%(pad)s}
ol{display:flex;gap:%(gap)dpx;list-style:none;margin:0 0 %(below)dpx;padding:0;font-size:%(sm)dpx;color:#9fb0c8}li{border-top:4px solid #43536d;padding-top:5px;flex:1;white-space:nowrap}
li.past{border-color:#9fb0c8}li.on{border-color:#ffc93c;color:#fff;font-weight:700}
#cap{font:700 %(lg)dpx/1.2 "Bricolage Grotesque";letter-spacing:-.01em;margin:0}
iframe{border:0;display:block;width:calc(100vw/%(zoom)s);height:calc((100vh - %(bar)dpx)/%(zoom)s);transform:scale(%(zoom)s);transform-origin:0 0}
#cur{position:absolute;left:0;top:0;width:26px;z-index:3;filter:drop-shadow(0 1px 2px #0006)}#cur.tap{scale:.8}</style>
<div id=bar><ol>%(steps)s</ol><p id=cap></p></div><iframe src="%(src)s"></iframe>
<svg id=cur viewBox="0 0 24 24"><path d="M4 2l15 11-7 1 4 7-3 1.500-4-7-5 5z" fill="#152238" stroke="#fff" stroke-width="1.600"/></svg>"""


class Tour:
    def __init__(self, pg, s, tmp):
        self.pg, self.s, self.tmp, self.frames, self.at = pg, s, tmp, [], (s["w"] * .6, s["h"] * .6)

    async def shot(self, ms):
        p = self.tmp / f"{len(self.frames):04d}.png"
        await self.pg.screenshot(path=p)
        self.frames.append((p, ms))

    async def js(self, code, arg=None):  # runs inside the explorer
        return await self.f.evaluate(code, arg)

    async def say(self, step, text):
        await self.pg.evaluate("([i,t])=>{document.querySelectorAll('li').forEach((l,n)=>{l.className=n<i?'past':n===i?'on':''});cap.textContent=t}", [step, text])

    async def go(self, route, wait):
        await self.js("h=>{location.hash='#/'+h}", route)
        await self.f.wait_for_selector(wait)
        await self.pg.wait_for_timeout(450)

    async def scroll(self, y, n=7):
        a = await self.js("()=>scrollY")
        b = await self.js("y=>Math.max(0,Math.min(y,document.documentElement.scrollHeight-innerHeight))", y)
        if abs(b - a) < 4: return
        for i in range(1, n + 1):
            t = i / n; t = t * t * (3 - 2 * t)
            await self.js("y=>scrollTo({top:y,behavior:'instant'})", a + (b - a) * t)
            await self.shot(60)

    async def inner(self, box, gap=110, n=8):
        """Scroll inside a box until the highlighted quote shows."""
        a, b = await self.js("([s,g])=>{const e=document.querySelector(s),m=document.getElementById('tourmark');return [e.scrollTop,e.scrollTop+m.getBoundingClientRect().top-e.getBoundingClientRect().top-g]}", [box, gap])
        for i in range(1, n + 1):
            t = i / n; t = t * t * (3 - 2 * t)
            await self.js("([s,y])=>document.querySelector(s).scrollTop=y", [box, a + (b - a) * t]); await self.shot(60)

    async def top(self, sel, gap=20):
        return await self.js("([s,g])=>document.querySelector(s).getBoundingClientRect().top+scrollY-g", [sel, gap])

    async def point(self, sel, click=True):
        """Move the pointer to an element, and press it."""
        r = await self.js("s=>{const r=document.querySelector(s).getBoundingClientRect();return [r.x+Math.min(r.width*.5,150),r.y+Math.min(r.height*.6,40)]}", sel)
        z, (x0, y0) = self.s["zoom"], self.at
        x1, y1 = r[0] * z, r[1] * z + self.s["bar"]
        assert 0 < x1 < self.s["w"] and self.s["bar"] < y1 < self.s["h"], f"{sel} is off screen: {x1:.0f},{y1:.0f}"
        for i in range(1, 7):
            t = i / 6; t = t * t * (3 - 2 * t)
            await self.pg.evaluate("([x,y])=>{cur.style.translate=`${x}px ${y}px`}", [x0 + (x1 - x0) * t, y0 + (y1 - y0) * t])
            await self.shot(50)
        self.at = (x1, y1)
        if click:
            await self.pg.evaluate("cur.classList.add('tap')"); await self.shot(160); await self.pg.evaluate("cur.classList.remove('tap')")
            await self.js("s=>document.querySelector(s).click()", sel)

    async def mark(self, sel, quote):
        """Highlight an exact quote in the explorer. Fails if it isn't there."""
        ok = await self.js("""([s,q])=>{const w=document.createTreeWalker(document.querySelector(s),4);for(let n;n=w.nextNode();){const i=n.data.indexOf(q);if(i<0)continue;
          const r=document.createRange(),m=document.createElement('mark');r.setStart(n,i);r.setEnd(n,i+q.length);m.id='tourmark';m.style.cssText='background:#ffe08a;color:inherit;padding:2px 0';document.getElementById('tourmark')?.removeAttribute('id');r.surroundContents(m);return true}return false}""", [sel, quote])
        assert ok, f"quote not found: {quote}"

    async def run(self):
        self.f = [f for f in self.pg.frames if f != self.pg.main_frame][0]
        wide = self.s["name"] == "tour"
        await self.f.wait_for_selector(".wcard"); await self.pg.evaluate("document.fonts.ready"); await self.pg.wait_for_timeout(700)
        await self.pg.evaluate("([x,y])=>{cur.style.translate=`${x}px ${y}px`}", list(self.at))
        # 1 the world
        await self.say(0, "Pick a world. Each one is a made-up company with all its files.")
        await self.shot(2300)
        await self.scroll(await self.top('.wcard[href="#/w/ostervale-city"]', 40), 10); await self.shot(500)
        await self.point('.wcard[href="#/w/ostervale-city"]')
        await self.f.wait_for_selector("#rail .reqs"); await self.pg.wait_for_timeout(600)
        await self.say(0, "This one is a small city in Indiana, on one day in October.")
        await self.shot(2600)
        # 2 the request
        await self.say(1, "Pick a request. What does the speedway owe for police cover?")
        link = f'#rail a[href="#/{CITY}/5d06d0fe"]'
        await self.scroll(await self.top(link, 220)); await self.point(link)
        await self.f.wait_for_selector("#reveal"); await self.pg.wait_for_timeout(500)
        await self.js("()=>scrollTo({top:0,behavior:'instant'})")
        await self.mark("#rail .txt", "State the outstanding balance and the overdue balance")
        await self.shot(700)
        if wide: await self.scroll(await self.top("#rail", 12)); await self.inner("#rail", 260)
        else: await self.scroll(await self.top("#tourmark", 190))
        await self.shot(2600)
        # 3 the files
        await self.say(2, "Read the files it had. None shows what was billed or paid.")
        await self.scroll(await self.top(".evbar", 90)); await self.point("#only"); await self.pg.wait_for_timeout(300)
        await self.shot(1500)
        await self.point('#map a[href$="Speedway_Detail_Agreement_2026.pdf"]')
        await self.f.wait_for_selector("#doc img"); await self.pg.wait_for_timeout(900)
        await self.scroll(await self.top("#doc", 60)); await self.shot(2300)
        # 4 the run
        await self.say(3, "Replay a real model at work, turn by turn.")
        await self.js("()=>scrollTo({top:0,behavior:'instant'})"); await self.go(RUN + "/0", "#rep .strip"); await self.shot(1500)
        for i in range(1, 9):
            await self.go(f"{RUN}/{i}", "#rep"); await self.shot(260)
        await self.go(RUN + "/9", "#rep")
        await self.say(3, "Turn 10: it can't find any record of the account.")
        await self.mark("#note .think", "There's no obvious accounts receivable ledger.")
        if not wide: await self.scroll(await self.top("#tourmark", 120))
        await self.shot(3000)
        await self.say(3, "Replay a real model at work, turn by turn.")
        for i in (12, 15, 18, 21, 24):
            await self.go(f"{RUN}/{i}", "#rep"); await self.shot(180)
        await self.go(RUN + "/27", "#rep"); await self.js("()=>document.querySelector('#more').click()")
        await self.say(3, "Turn 28: it assumes nothing was paid, then writes that as fact.")
        await self.mark("#note .think", "Since no payment records exist, assume none. I'll state \"No payment has been received on either invoice.\"")
        if wide:  # keep the long reasoning in view beside the code it came with
            await self.js("()=>{const t=document.querySelector('#note .think');t.style.cssText+='overflow:auto;max-height:'+(innerHeight-t.getBoundingClientRect().top-scrollY-16)+'px'}")
            await self.shot(500); await self.inner("#note .think")
        else: await self.shot(500); await self.scroll(await self.top("#tourmark", 200), 8)
        await self.shot(3600)
        # 5 the marking
        await self.say(4, "See what it handed in and how each check was marked.")
        await self.go(RUN + "/result", "#chks"); await self.js("()=>scrollTo({top:0,behavior:'instant'})"); await self.pg.wait_for_timeout(500); await self.shot(2300)
        await self.scroll(await self.top("#out" if wide else "#chks", 70), 9); await self.shot(2300)
        await self.say(4, "It met 17 of 22 checks but missed 2 of the 3 core ones. Score: 36%.")
        await self.scroll(await self.top(".sum", 30), 8); await self.shot(4200)


def encode(t, s):
    lst = t.tmp / "list.txt"
    lst.write_text("".join(f"file '{p}'\nduration {ms / 1000}\n" for p, ms in t.frames) + f"file '{t.frames[-1][0]}'\n")
    gif = ASSETS / f"{s['name']}.gif"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-fps_mode", "vfr", "-filter_complex",
                    "[0]split[a][b];[a]palettegen=max_colors=128:stats_mode=full[p];[b][p]paletteuse=dither=none:diff_mode=rectangle", "-loop", "0", gif], check=True)
    still = t.frames[0][0]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", still, "-q:v", "3", ASSETS / f"{s['name']}-still.jpg"], check=True)
    print(f"{gif.name}: {gif.stat().st_size / 1e6:.1f} MB, {len(t.frames)} frames, {sum(ms for _, ms in t.frames) / 1000:.0f} s")


async def record(b, key):
    s = SIZES[key]; wide = key == "wide"
    pg = await b.new_page(viewport={"width": s["w"], "height": s["h"]}, device_scale_factor=s["dpr"])
    html = SHELL % dict(bar=s["bar"], zoom=s["zoom"], src=BASE + X, pad="16px 28px" if wide else "13px 14px", gap=14 if wide else 6, below=13 if wide else 10,
                        sm=17 if wide else 12, lg=29 if wide else 22, steps="".join(f"<li>{x if wide else x.replace('The ', '').capitalize()}</li>" for x in STEPS))
    await pg.route("**/tour.html", lambda r: r.fulfill(content_type="text/html", body=html))
    await pg.goto(BASE + "tour.html")
    tmp = Path(tempfile.mkdtemp(prefix=f"tour-{key}-"))
    t = Tour(pg, s, tmp)
    try: await t.run()
    except Exception: await pg.screenshot(path=tmp / "failed.png"); print("stopped, see", tmp / "failed.png"); raise
    encode(t, s)
    print("frames in", tmp)


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(channel="chrome")
        await asyncio.gather(*(record(b, k) for k in (sys.argv[1:] or SIZES)))

asyncio.run(main())
