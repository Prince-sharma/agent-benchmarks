#!/usr/bin/env python3
"""
Build the public website into docs/ (GitHub Pages serves that folder).

    python3 site/build.py            # rebuild everything
    python3 -m http.server 8770 -d docs

One file per benchmark, site/benchmarks/<slug>.toml, drives the landing page and that benchmark's overview page.
The explorers are copied from <slug>/viewer/, with anything the benchmark's authors asked not to
publish removed first (see PUBLISH below). The build fails if a check at the end finds a leak.
"""
import html, json, re, shutil, sys, tomllib
from pathlib import Path

import tasks  # site/tasks.py: one page per APEX-Agents-Pro task

ROOT = Path(__file__).resolve().parent.parent
SITE, OUT = ROOT / "site", ROOT / "docs"
REPO = "https://github.com/Prince-sharma/agent-benchmarks"
esc = html.escape


# ----------------------------------------------------------------- what may be published, per benchmark
def scrub(text):
    """Local paths say who ran it and nothing else."""
    return text.replace(str(ROOT.parent), "/home/user").replace(str(Path.home()), "/home/user")


def load(p):
    return json.loads(scrub(p.read_text()))


def dump(obj, p):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":")))


def publish_apex(src, dst):
    """CC BY 4.0, but Mercor asks for no scraping: rubric and gold answer only for the tasks we ran."""
    idx = load(src / "index.json")
    for t in idx["tasks"]:
        if not t["runs"]:
            t["withheld"] = {"criteria": len(t.pop("rubric"))}
            t.pop("gold_response")
    dump(idx, dst / "index.json")
    for p in (src / "runs").glob("*.json"):
        dump(load(p), dst / "runs" / p.name)


def publish_revbench(src, dst):
    """RevBench: "reference solutions and grading rubrics. Please do not publish them"."""
    idx = load(src / "index.json")
    for t in idx["tasks"]:
        for c in t["criteria"] + t["checks"]:
            for k in ("text", "fail_if", "file", "group", "role", "kind"):
                c[k] = None
        for k in ("reference_facts", "gates", "score_groups"):
            t[k] = None
        t["readme"] = ""  # the author's notes describe the traps
    dump(idx, dst / "index.json")
    for p in (src / "runs").glob("*.json"):
        r = load(p)
        g = r.get("grading") or {}
        g["items"] = [{k: i.get(k) for k in ("id", "passed", "weight", "type", "critical")} | {"text": None} for i in g.get("items", [])]
        for k in ("colleagues", "events"):  # grader's log names the rubric's hidden topics
            g[k] = None
        dump(r, dst / "runs" / p.name)


def publish_all(src, dst):
    """Permissive licence, public task set: copy everything."""
    for p in src.rglob("*.json"):
        dump(load(p), dst / p.relative_to(src))


def publish_with_images(src, dst):
    """CC BY 4.0, no limits in the card: everything, with the page images the explorer shows."""
    publish_all(src, dst)
    small = src.parent / "cache/small"  # made by apex-agents-pro/viewer/shrink.py
    want = {f.name for f in (src / "img").glob("*.webp")}
    if want - {f.name for f in small.glob("*.webp")}:
        raise SystemExit("apex-agents-pro: run viewer/shrink.py first")
    (dst / "img").mkdir(parents=True)
    for n in want:
        shutil.copy2(small / n, dst / "img" / n)


PUBLISH = {"apex-agents": publish_apex, "apex-agents-pro": publish_with_images, "revenuebench": publish_revbench, "automationbench": publish_all}


# ----------------------------------------------------------------- pages
def page(title, desc, body, depth, current="", head=""):
    up = "../" * depth or "./"
    nav = "".join(f'<a href="{up}{h}"{" aria-current=page" if k == current else ""}>{t}</a>'
                  for k, h, t in (("tasks", "apex-agents-pro/tasks/", "Tasks"), ("bench", "#benchmarks", "Benchmarks"), ("guide", "guide/", "Guide")))
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<link rel="icon" href="{up}assets/icon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible:ital,wght@0,400;0,700;1,400&family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{up}assets/style.css">
{head}</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site"><div class="in"><a class="name" href="{up}">Agent benchmarks, opened up</a><nav>{nav}<a href="{REPO}">GitHub</a></nav></div></header>
<main id="main">
{body}
</main>
<footer class="site"><div class="in">
<p>An independent project. Not affiliated with the benchmark authors. Our scores come from small local runs and are not official results.</p>
<p><a href="{REPO}">Source and run scripts</a> <a href="{REPO}/blob/main/THIRD_PARTY.md">Credits and licences</a> <a href="{REPO}/issues">Report a mistake</a></p>
</div></footer>
</body>
</html>
"""


def table(t, cls=""):
    num = set(t.get("num", []))
    cell = lambda tag, i, v: f"<{tag}{' class=n' if i in num else ''}>{v}</{tag}>"
    return (f'<div class="scroll"><table class="{cls}"><thead><tr>' + "".join(cell("th", i, h) for i, h in enumerate(t["head"])) + "</tr></thead><tbody>"
            + "".join("<tr>" + "".join(cell("td", i, v) for i, v in enumerate(r)) + "</tr>" for r in t["rows"]) + "</tbody></table></div>")


def clock(s):
    return f"{int(s) // 60}:{int(s) % 60:02d}"


def videos(b):
    return [b["video"]] + ([b["video2"]] if "video2" in b else [])


def poster(b, i):  # the second video's poster is <slug>-2.jpg
    return "poster.jpg" if i == 0 else f"poster{i + 1}.jpg"


def watch(b, i, v):
    chapters = "".join(f'<li><button type="button" data-t="{t}"><span>{clock(t)}</span>{esc(n)}</button></li>' for t, n in v["chapters"])
    return f"""<section class="watch" aria-label="{esc(v.get('title', 'Video'))}">
<video controls preload="none" playsinline poster="video/{poster(b, i)}" src="video/{v['file']}"></video>
<div><h2>{esc(v.get('title', 'Watch the walkthrough'))}</h2><p>{v['about']}</p><ol class="chapters">{chapters}</ol></div>
</section>"""


def overview(b):
    links = "".join(f'<li><a href="{u}">{esc(n)}</a></li>' for n, u in b["sources"])
    body = f"""<div class="in">
<p class="crumb"><a href="../#benchmarks">All benchmarks</a></p>
<h1>{esc(b['name'])}</h1>
<p class="lead">{b['lead']}</p>
<p class="actions"><a class="btn" href="explorer/">{esc(b['explorer_label'])}</a>{f'<a class="btn quiet" href="tasks/">Browse all {b["tasks"]} tasks</a>' if b['slug'] == tasks.SLUG else ''}</p>

{chr(10).join(watch(b, i, v) for i, v in enumerate(videos(b)))}

<div class="prose">
<h2>What it tests</h2>{b['tests']}
<h2>How a run is scored</h2>{b['scoring']}
</div>
<dl class="facts">{''.join(f'<div><dt>{esc(k)}</dt><dd>{x}</dd></div>' for k, x in b['facts'])}</dl>

<section><h2>What happened when we ran it</h2>
<div class="prose">{b['results']['intro']}</div>
{table(b['results'])}
<p class="note">{b['results']['note']}</p></section>

<section><h2>What the transcripts showed</h2>
<div class="lessons">{''.join(f'<article><h3>{esc(l["title"])}</h3><p>{l["body"]}</p>' + (f'<p><a href="{l["href"]}">{esc(l["link"])}</a></p>' if l.get("href") else '') + '</article>' for l in b['lessons'])}</div></section>

<div class="prose">
<h2>How our setup differs from the official one</h2><ul>{''.join(f'<li>{d}</li>' for d in b['differences'])}</ul>
<h2>What this site leaves out</h2>{b['withheld']}
<h2>Sources</h2><ul>{links}</ul>
<p>To run it yourself, follow the <a href="{REPO}/tree/main/{b['slug']}#readme">{esc(b['name'])} folder on GitHub</a>.</p>
</div>
</div>
<script>
document.querySelectorAll('.chapters button').forEach(b => b.onclick = () => {{ const v = b.closest('.watch').querySelector('video'), t = +b.dataset.t;
  const go = () => {{ v.currentTime = t; v.play(); }};
  if (v.readyState >= 1) go(); else {{ v.addEventListener('loadedmetadata', go, {{once: true}}); v.preload = 'auto'; v.load(); }} }});
</script>"""
    return page(f"{b['name']}: how it works, and what happened when we ran it", b["summary"], body, 1, "bench")


EXAMPLE = "5d06d0fe__deepseekv4.1-flash-1214"  # the APEX-Agents-Pro run the landing page walks through; site/tour.py records it
# turn: (button, exact words from that turn, why it matters)
MOMENTS = {
    7: ("Turn 7: it looks for the account", "There must be an accounts receivable ledger somewhere.",
        "It has read the shift log and the contract. Now it needs to know what was billed and paid, so it searches all 63 files."),
    10: ("Turn 10: it finds nothing", "There's no obvious accounts receivable ledger. Hmm. Maybe the account balance must be derived from the detail log and agreement",
         "This is the catch, and it has found it. A good memo would say so. This one starts looking for a way to fill the gap."),
    23: ("Turn 23: it guesses at the test", "The task designer probably assumes the September invoice is overdue by 10/30.",
         "No file shows that an invoice was ever sent. The model stops asking what the records say, and starts asking what the test wants."),
    28: ("Turn 28: a guess becomes a fact", "We don't have payment records. We can state \"No payments have been received on the account.\" Is that supported?|Since no payment records exist, assume none.",
         "It asks the right question, then answers it with an assumption. The assumption goes into the memo as a fact."),
    82: ("Turn 82: its last check", "**No hedging.** Yes.|I'm confident. Let me write the final answer",
         "It goes back over the balance, the wording and the file name. The missing records don't come up."),
}


def turn_kind(s):
    """What a turn did. The same rules as describe() and turn() in apex-agents-pro/viewer/src/app.js."""
    def kind(c):
        n = c["name"]
        if n == "final_answer": return "done"
        if n == "todo_write" or n.startswith("toolbelt_"): return "plan"
        if n.startswith("code_execution"):
            code = json.dumps(c["args"], ensure_ascii=False, separators=(",", ":"))
            return "write" if re.search(r"""\.save\(|to_excel|write_text|open\([^)]*['"][wa]b?['"]|\bcat >|SaveAs|writeFile""", code) else "work"
        assert n.startswith(("filesystem", "pdfs")), n
        return "read"
    order = ["plan", "read", "work", "write", "done"]
    return max(map(kind, s["calls"]), key=order.index) if s["calls"] else "done" if s["say"] else "plan"


def example():
    """The landing page's worked example, straight from the run and its world. Stops the build if the page's claims no longer hold."""
    data = ROOT / "apex-agents-pro/viewer/data"
    r, w, co = load(data / f"runs/{EXAMPLE}.json"), load(data / f"worlds/{EXAMPLE[:8]}.json"), load(data / "co/ostervale-city.json")
    turns = []
    for i, s in enumerate(r["steps"], 1):
        parts = re.split(r"(?<=[.!?])\s+(?=[A-Z])", " ".join(s["think"].split()))
        said = parts[0] if len(" ".join(parts[:2])) > 330 else " ".join(parts[:2])
        said = said if len(said) < 330 else said[:325].rsplit(" ", 1)[0] + " …"
        if i in MOMENTS:
            quotes = MOMENTS[i][1].split("|")
            assert all(q in s["think"] for q in quotes), f"landing page: quote not in turn {i}"
            said = " … ".join(quotes).replace("**", "")
        turns.append([turn_kind(s), said] + ([MOMENTS[i][2]] if i in MOMENTS else []))
    ev = {p for c in w["rubric"] for p in c["refs"]}
    memo = r["outputs"][0]["sha"]
    text = " ".join(json.dumps(load(data / f"files/{memo}.json"), ensure_ascii=False).replace("\\n", " ").split())
    assert "No payment has been received on the account" in text and "$2,015.00" in text and "it was issued 09/30/2026" in text
    looks = sum(any("read_image" in c["name"] for c in s["calls"]) for s in r["steps"])
    assert [c["core"] for c in w["rubric"]].count(True) == 3 and (r["met"], r["n"], looks) == (17, 22, 17), "landing page: the marks or the layout checks changed"
    for q in ("State the outstanding balance and the overdue balance", "with no hedging"): assert w["prompt"].count(q) == 1, q
    asked = esc(w["prompt"]).replace("State the outstanding balance and the overdue balance", "<mark>State the outstanding balance and the overdue balance</mark>").replace("with no hedging", "<mark>with no hedging</mark>")
    asked = "".join(f"<p>{x}</p>" for x in asked.split("\n\n"))
    assert (len(ev), r["core_failed"], r["core"]) == (3, 2, 3) and all(p.startswith("Police/") for p in ev)
    depts, ndepts = tasks.departments(co, {f["path"] for f in w["files"]}, ev)
    return {"TURNS": json.dumps(turns, ensure_ascii=False).replace("</", "<\\/"), "NTURNS": str(len(turns)),
            "BLOCKS": "".join(f'<span class="{t[0]}" style="--i:{i}" data-i="{i}"></span>' for i, t in enumerate(turns)),
            "MOMENTS": "".join(f'<button type="button" data-i="{n - 1}">{esc(m[0])}</button>' for n, m in MOMENTS.items()),
            "DEPTS": depts, "NDEPTS": str(ndepts), "NFILES": str(len(w["files"])), "ASKED": asked, "LOOKS": str(looks), "MINS": str(round(r["secs"] / 60)), "TASKURL": f"apex-agents-pro/tasks/{EXAMPLE[:8]}/", "NCHECKS": str(r["n"]), "NMET": str(r["met"]),
            "SHARE": f"{r['share']:.0%}", "SCORE": f"{r['reward']:.0%}", "RUNURL": f"apex-agents-pro/explorer/#/r/{EXAMPLE}/",
            "MEMO": f"apex-agents-pro/explorer/data/img/{memo}-1.webp"}


def landing(bs, ran):
    rows = "".join(f"""<article class="bench">
<a class="thumb" href="{b['slug']}/" tabindex="-1" aria-hidden="true"><img src="{b['slug']}/video/poster.jpg" alt="" width="640" height="360" loading="lazy"></a>
<div><h3><a href="{b['slug']}/">{esc(b['name'])}</a></h3>
<p class="q">{esc(b['question'])}</p>
<p>{b['card']}</p>
<p class="links"><a href="{b['slug']}/">Overview and {f"two videos ({b['video']['minutes']} and {b['video2']['minutes']} minutes)" if 'video2' in b else f"{b['video']['minutes']}-minute video"}</a> <a href="{b['slug']}/explorer/">{esc(b['explorer_label'])}</a></p></div>
<dl><div><dt>Made by</dt><dd>{esc(b['maker'])}</dd></div><div><dt>Tasks</dt><dd>{b['tasks']}</dd></div><div><dt>Runs you can replay</dt><dd>{b['runs']}</dd></div><div><dt>Graded by</dt><dd>{esc(b['graded_by'])}</dd></div></dl>
</article>""" for b in bs)
    words = ["No", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten"]
    t = (SITE / "pages/index.html").read_text()
    count = words[len(bs)] if len(bs) < 11 else str(len(bs))
    more = "".join(tasks.row(w, name, score, "apex-agents-pro/tasks/") for w, name, score in sorted(ran, key=lambda x: -x[2]) if w["id"] != EXAMPLE[:8])
    fill = example() | {"MORE": more, "NRAN": str(len(ran)), "ROWS": rows, "COUNT": count, "count": count.lower(), "RUNS": str(sum(b["runs"] for b in bs)), "REPO": REPO}
    for k, v in fill.items():
        t = t.replace("{{" + k + "}}", v)
    return page("Agent benchmarks, opened up", "See what AI benchmarks really test. Open a real task, look through the files the model was given, replay every step it took, and see how its work was marked.", t, 0)


def explorer(b, dst):
    slug, src = b["slug"], ROOT / b["slug"] / "viewer"
    h = (src / "index.html").read_text()
    back = '<a href="../" style="font-size:13px;white-space:nowrap">Back to overview</a>'
    anchor = '<div class="brand">' if '<div class="brand">' in h else "<header>\n  <h1>"
    assert h.count(anchor) == 1, f"{slug}: explorer header changed"
    h = h.replace(anchor, back + anchor if anchor.startswith("<div") else f"<header>\n  {back}\n  <h1>")
    h = h.replace(f'src="video/{b["video"]["source"]}"', f'src="../video/{b["video"]["file"]}"')
    if b.get("noindex"):
        h = h.replace("</title>", '</title>\n<meta name="robots" content="noindex, noarchive">', 1)
    (dst / "explorer").mkdir(parents=True)
    (dst / "explorer/index.html").write_text(h)
    for extra in src.glob("*.js"):
        shutil.copy(extra, dst / "explorer")
    PUBLISH[slug](src / "data", dst / "explorer/data")


# ----------------------------------------------------------------- checks
def words8(s):
    w = re.findall(r"[a-z0-9$%']+", s.lower())
    return {" ".join(w[i:i + 8]) for i in range(len(w) - 7)}


def check():
    bad = []
    files = [p for p in OUT.rglob("*") if p.suffix in (".html", ".json", ".js", ".css")]
    keys = {v.strip().strip("\"'") for f in [ROOT / ".env"] if f.exists() for v in re.findall(r"=(.+)", f.read_text())}
    for p in files:
        t = p.read_text()
        if any(len(k) > 15 and k in t for k in keys): bad.append(f"API key in {p}")
        if str(Path.home()) in t or re.search(r"@sarvam\.ai|hf_[A-Za-z0-9]{30}|gh[pousr]_[A-Za-z0-9]{30}", t): bad.append(f"personal detail in {p}")
    rb = json.loads((ROOT / "revenuebench/viewer/data/index.json").read_text())
    pub = OUT / "revenuebench/explorer/data"
    for t in json.loads((pub / "index.json").read_text())["tasks"]:
        if any(c["text"] for c in t["criteria"] + t["checks"]) or t["reference_facts"] or t["readme"]: bad.append(f"RevBench rubric text: {t['id']}")
    rubric = set().union(*(words8(c["text"] or "") for t in rb["tasks"] for c in t["criteria"] + t["checks"]))
    for p in (pub / "index.json", *pub.glob("runs/*.json")):
        d = json.loads(p.read_text()); d.pop("steps", None); d.pop("outputs", None)  # the model's own words may coincide
        hits = words8(json.dumps(d, ensure_ascii=False)) & rubric
        if len(hits) > 12: bad.append(f"{len(hits)} rubric phrases in {p.name}: {sorted(hits)[:4]}")
        elif hits: print(f"  note: {len(hits)} short phrases shared with the rubric in {p.name}: {sorted(hits)[:3]}")
    for t in json.loads((OUT / "apex-agents/explorer/data/index.json").read_text())["tasks"]:
        if not t["runs"] and ("rubric" in t or "gold_response" in t): bad.append(f"APEX answer: {t['task_id']}")
    for p in OUT.rglob("*.html"):  # local links
        if "explorer" in p.parts: continue
        for u in re.findall(r'(?:href|src|srcset|poster)="([^"#]+)', p.read_text()):
            if u.startswith(("http", "data:", "mailto:")): continue
            q = (p.parent / u).resolve()
            if not (q.is_file() or (q / "index.html").is_file()): bad.append(f"broken link {u} in {p.relative_to(OUT)}")
    big = [p for p in OUT.rglob("*") if p.is_file() and p.stat().st_size > 95e6]
    bad += [f"over GitHub's 100 MB limit: {p}" for p in big]
    print(f"docs/: {sum(p.stat().st_size for p in OUT.rglob('*') if p.is_file()) / 1e6:.0f} MB, {sum(1 for p in OUT.rglob('*') if p.is_file())} files")
    print("PROBLEMS:\n  " + "\n  ".join(bad) if bad else "checks passed")
    return bool(bad)


def main():
    bs = sorted((tomllib.loads(p.read_text()) for p in (SITE / "benchmarks").glob("*.toml")), key=lambda b: b["order"], reverse=True)
    need = [ROOT / b["slug"] / "video" / v.get("public", v["source"]) for b in bs for v in videos(b)] + [ROOT / b["slug"] / "viewer/data/index.json" for b in bs]
    if gone := [str(p.relative_to(ROOT)) for p in need if not p.exists()]:  # check first: the next line empties docs/
        sys.exit("Missing, so nothing was built:\n  " + "\n  ".join(gone) + "\nA published video can be recovered with: git show HEAD:docs/<benchmark>/video/<file> > <path above>")
    shutil.rmtree(OUT, ignore_errors=True)
    shutil.copytree(SITE / "assets", OUT / "assets")
    (OUT / ".nojekyll").touch()
    (OUT / "sarvam-sprint").mkdir()
    shutil.copyfile(SITE / "pages/sarvam-sprint.html", OUT / "sarvam-sprint/index.html")
    for b in bs:
        dst = OUT / b["slug"]
        (dst / "video").mkdir(parents=True)
        for i, v in enumerate(videos(b)):
            shutil.copy(ROOT / b["slug"] / "video" / v.get("public", v["source"]), dst / "video" / v["file"])
            shutil.copy(SITE / "posters" / f"{b['slug']}{f'-{i + 1}' if i else ''}.jpg", dst / "video" / poster(b, i))
        (dst / "index.html").write_text(overview(b))
        explorer(b, dst)
    ran = tasks.build(ROOT, load, page, OUT / tasks.SLUG, bs)
    (OUT / "index.html").write_text(landing(bs, ran))
    (OUT / "guide").mkdir()
    (OUT / "guide/index.html").write_text(page("How to read an AI agent benchmark", "A plain-English guide to tasks, harnesses, graders and scores, with real examples.",
                                               (SITE / "pages/guide.html").read_text().replace("{{REPO}}", REPO), 1, "guide"))
    sys.exit(check())


if __name__ == "__main__":
    main()
