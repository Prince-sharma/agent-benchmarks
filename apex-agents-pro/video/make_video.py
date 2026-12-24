#!/usr/bin/env python3
"""
Render the APEX-Agents-Pro explainer video.

scenes.py defines SCENES: a list of scenes. Each scene is either a slide (`html`) or a page of the
trajectory viewer (`url`), and has `segments`: [{"step": k, "say": "...", "js": "..."}].
For every segment we: synthesise narration with Sarvam TTS (bulbul:v3), screenshot the scene with
slide elements whose data-step <= k revealed (or after running `js` on the viewer page), and hold
that frame for the narration's length. Segments are then concatenated into video/apex_agents_pro_explainer.mp4.

CAPTIONS=1 skips the voice and shows the same words as captions, for when there is no API credit.

Run (viewer server must be on :8768; uses the apex-agents uv env for httpx + playwright):
    cd ../apex-agents/archipelago/grading && uv run python ../../../apex-agents-pro/video/make_video.py
"""

import base64
from concurrent.futures import ThreadPoolExecutor
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import httpx
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BUILD = HERE / "build"
AUDIO = BUILD / "audio"
FRAMES = BUILD / "frames"
CLIPS = BUILD / "clips"
OUT = HERE / "apex_agents_pro_explainer.mp4"
W, H = 1920, 1080
SPEAKER = os.environ.get("TTS_SPEAKER", "shubh")
PACE = float(os.environ.get("TTS_PACE", "1.05"))
CAPTIONS = bool(os.environ.get("CAPTIONS"))  # CAPTIONS=1: no voice; the narration appears as timed text under the picture


def chunks(say):
    """Split narration into captions of at most two lines, at sentence ends where possible."""
    out = []
    for s in re.split(r"(?<=[.?!]) +", say):
        if out and len(out[-1]) + len(s) < 150: out[-1] += " " + s
        else: out.append(s)
    return out


CAP_PAGE = """<body style="margin:0;width:1920px;height:1080px;background:#16324f;overflow:hidden"><img style="display:block;margin:0 auto;height:908px"><p style="margin:0;height:172px;padding:0 150px;display:grid;place-items:center;text-align:center;text-wrap:balance;color:#fff;font:400 40px/1.35 'Atkinson Hyperlegible',system-ui,sans-serif"></p>"""


def env_keys():
    """The main key, then the backup: a key that is out of credit (HTTP 402) is skipped."""
    env = dict(l.strip().split("=", 1) for l in open(ROOT.parent / ".env") if "=" in l)
    keys = [env[n].strip().strip("\"'") for n in ("sarvam_token_factory", "sarvam_token_factory_backup") if env.get(n)]
    return keys or sys.exit("sarvam_token_factory missing in .env")


def tts(text, keys):
    h = hashlib.sha1(f"{SPEAKER}|{PACE}|{text}".encode()).hexdigest()[:16]
    p = AUDIO / f"{h}.wav"
    if not p.exists():
        for key in keys:
            r = httpx.post("https://api.sarvam.ai/text-to-speech", timeout=120,
                           headers={"api-subscription-key": key},
                           json={"text": text, "target_language_code": "en-IN", "model": "bulbul:v3",
                                 "speaker": SPEAKER, "pace": PACE, "speech_sample_rate": 44100})
            if r.status_code != 402: break
        r.raise_for_status()
        p.write_bytes(b"".join(base64.b64decode(a) for a in r.json()["audios"]))
    return p


def duration(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", str(p)]).strip())


SLIDE_CSS = (HERE / "slide.css").read_text()


def slide_doc(body):
    return f"""<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible:wght@400;700&family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700&display=swap" rel="stylesheet">
<style>{SLIDE_CSS}</style></head><body><div class="slide">{body}</div>
<script>function setStep(k){{document.querySelectorAll('[data-step]').forEach(e=>e.classList.toggle('hide', +e.dataset.step>k))}}</script>
</body></html>"""


def main():
    for d in (AUDIO, FRAMES, CLIPS):
        d.mkdir(parents=True, exist_ok=True)
    spec = importlib.util.spec_from_file_location("scenes", HERE / "scenes.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    scenes = mod.SCENES
    only = set(sys.argv[1:])  # optionally render a subset of scene ids for previews
    keys = [] if CAPTIONS else env_keys()

    jobs = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome")  # use installed Google Chrome
        page = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        if CAPTIONS:
            cap = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
            cap.set_content(slide_doc("").split("<style>")[0] + "</head>" + CAP_PAGE, wait_until="networkidle")
        for si, sc in enumerate(scenes):
            sid = sc.get("id", f"s{si:02d}")
            if only and sid not in only:
                continue
            if "html" in sc:
                page.set_content(slide_doc(sc["html"]), wait_until="networkidle")
            for gi, seg in enumerate(sc["segments"]):
                if "url" in sc:
                    url = seg.get("url", sc["url"])
                    if gi == 0 or not page.url.startswith(url):
                        if gi == 0:  # after a slide, a hash-only change would keep the slide on screen
                            page.goto("about:blank")
                        page.goto(url, wait_until="networkidle")
                        page.wait_for_timeout(800)
                    if seg.get("js"):
                        page.evaluate(seg["js"])
                        page.wait_for_timeout(1100)
                else:
                    page.evaluate(f"setStep({seg.get('step', 99)})")
                    page.wait_for_timeout(120)
                frame = FRAMES / f"{si:02d}_{gi:02d}.png"
                page.screenshot(path=str(frame))
                if not CAPTIONS:
                    jobs.append((sid, gi, frame, CLIPS / f"{si:02d}_{gi:02d}.mp4", seg))
                    continue
                b64 = base64.b64encode(frame.read_bytes()).decode()
                cap.evaluate("b => { const i = document.images[0]; i.src = 'data:image/png;base64,' + b; return i.decode() }", b64)
                for ci, text in enumerate(chunks(seg["say"])):
                    cap.evaluate("t => { document.querySelector('p').textContent = t }", text)
                    cf = FRAMES / f"{si:02d}_{gi:02d}_{ci}.png"
                    cap.screenshot(path=str(cf))
                    jobs.append((sid, gi, cf, CLIPS / f"{si:02d}_{gi:02d}_{ci}.mp4", {"say": text}))
        browser.close()

    def build(job):  # narration + encode; independent per segment, so a small pool is safe
        sid, gi, frame, clip, seg = job
        if CAPTIONS:  # reading speed: about 190 words a minute, plus a moment to look at the picture
            dur = max(2.6, 1.1 + len(seg["say"].split()) / 3.2)
            sound = ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono"]
        else:
            wav = tts(seg["say"], keys)
            dur, sound = duration(wav) + seg.get("pad", 0.45), ["-i", str(wav)]
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", str(frame), *sound,
                        "-af", f"apad=pad_dur={seg.get('pad', 0.45)}", "-t", f"{dur:.3f}",
                        "-c:v", "libx264", "-tune", "stillimage", "-pix_fmt", "yuv420p", "-r", "30", "-threads", "2",
                        "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-ac", "1", str(clip)], check=True)
        print(f"[{sid}] seg {gi}: {dur:5.1f}s  {seg['say'][:70]}", flush=True)
        return clip, sid, dur

    with ThreadPoolExecutor(4) as pool:
        done = list(pool.map(build, jobs))
    clips, starts, t = [], {}, 0.0
    for c, sid, dur in done:
        starts.setdefault(sid, round(t)); t += dur; clips.append(c)
    (BUILD / "starts.json").write_text(json.dumps(starts, indent=1))  # chapter times for the site

    lst = BUILD / "concat.txt"
    lst.write_text("".join(f"file '{c}'\n" for c in clips))
    out = OUT if not only else HERE / "preview.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-c", "copy", "-movflags", "+faststart", str(out)], check=True)
    print(f"wrote {out}  ({duration(out)/60:.1f} min)")


if __name__ == "__main__":
    main()
