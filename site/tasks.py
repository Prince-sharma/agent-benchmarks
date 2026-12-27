"""One page per APEX-Agents-Pro task, plus the list of all of them. Called by site/build.py.

Everything comes from apex-agents-pro/viewer/data, the same files the explorer reads, so the two can't disagree.
"""
import html, json, re
from datetime import date
from urllib.parse import quote

esc = html.escape
SLUG = "apex-agents-pro"
SHORT = {"deepseekv4.1-flash-1214": "Newer", "deepseekv4.1-flash-1017": "Older"}  # two releases of one model


def pct(x): return f"{x:.0%}"
WORDS = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]
def word(n): return WORDS[n] if n < 10 else str(n)
def plural(n, w): return f"{n} {w}{'' if n == 1 else 's'}"
def base(p): return p.split("/")[-1]
def nice(p): return re.sub(r"\.\w+$", "", base(p)).replace("_", " ")
def enc(p): return "/".join(quote(x, safe="") for x in p.split("/"))
def day(iso): d = date.fromisoformat(iso); return f"{d:%B} {d.day}, {d.year}"
def score_tag(w, ran): return f"<span>{pct(ran[w['id']])}</span>" if w["id"] in ran else ""


def departments(co, files, evidence, href=None):
    """Every file in the world as a small square, by department. Evidence is gold and comes first."""
    out = []
    for room in co["rooms"]:
        here = sorted((p for p in room["files"] if p in files), key=lambda p: p not in evidence)
        if here:
            out.append(f'<div><span>{esc(room["name"])}</span><span>' + "".join(f'<i{" class=ev" if p in evidence else ""}></i>' for p in here) + "</span></div>")
    return "".join(out), len(out)


def checks(world, runs):
    head = ""
    if runs:
        names = "".join(f"<b>{SHORT[r['model']]}</b>" for r in runs) if len(runs) > 1 else ""
        head = f'<p class="cols" aria-hidden="true">{names}</p>' if names else ""
    verdicts = [{v["id"]: v for v in r["verdicts"]} for r in runs]
    rows = []
    for c in sorted(world["rubric"], key=lambda c: (not c["core"], -c["share"])):
        marks = "".join(f'<span class="{"ok" if v[c["id"]]["met"] else "no"}">{"Met" if v[c["id"]]["met"] else "Missed"}</span>' for v in verdicts)
        more = ""
        for r, v in zip(runs, verdicts):
            if v[c["id"]]["reason"]:
                who = f"{SHORT[r['model']]} release: what the judge said" if len(runs) > 1 else "What the judge said"
                more += f"<h4>{who}</h4><p>{esc(v[c['id']]['reason'])}</p>"
        if c["why"]:
            more += f"<h4>Why it matters, in the author's words</h4><p>{esc(c['why'])}</p>"
        if c["how"] == "app state":
            more += "<p>Checked against the records in the app after the run, not by the judge.</p>"
        core = '<em class="core">Core</em> ' if c["core"] else ""
        text = f'<span class="marks">{marks}</span><span>{core}{esc(c["text"])}</span><span class="wt">{c["share"]:.1%}</span>'
        rows.append(f"<details><summary>{text}</summary><div>{more}</div></details>" if more else f'<div class="row">{text}</div>')
    return head + "".join(rows)


def task_page(w, world, co_row, co, runs, models, prev, nxt, siblings, ran):
    X = "../../explorer/"
    here = f"{X}#/w/{co_row['slug']}/{w['id']}"
    evidence = {p for c in world["rubric"] for p in c["refs"]}
    files = {f["path"]: f for f in world["files"]}
    rows, ndept = departments(co, files, evidence)
    main = runs[0] if runs else None
    go = (f'<a class="btn" href="{X}#/r/{main["id"]}/0">Replay the run</a><a class="btn quiet" href="{here}">Explore this world</a>' if main
          else f'<a class="btn" href="{here}">Explore this world</a>')
    apps = f", and {plural(len(w['apps']), 'live app')}" if w["apps"] else ""
    facts = [("World", f'<a href="{X}#/w/{co_row["slug"]}">{esc(co_row["name"])}</a>, {esc(co_row["what"][0].lower() + co_row["what"][1:])}'), ("Field", esc(w["domain"])),
             ("Set on", day(w["as_of"])), ("Has to hand in", esc(w["makes"])), ("Can look at", f"{plural(len(files), 'file')}{apps}"), ("Marked on", f"{w['n_criteria']} checks, {w['n_core']} of them core")]
    ev = "".join(f'<li><a href="{here}/file/{enc(p)}">{esc(nice(p))}</a><span>{esc(" / ".join(p.split("/")[:-1]).replace("_", " ") or "Top level")}</span></li>' for p in sorted(evidence))
    evidence_html = (f'<div><h3>Where the answer is</h3><p>The marking rests on {"this one" if len(evidence) == 1 else f"these {len(evidence)}"} of the {len(files)} files. The model isn\'t told which.</p><ul class="evlist">{ev}</ul></div>' if evidence
                     else "<div><h3>Where the answer is</h3><p>For this task, the benchmark doesn't name the files its marking rests on.</p></div>")
    result = ""
    if runs:
        body = "".join(f"""<tr><td><b>{esc(models[r['model']]['name'])}</b></td><td class="n"><b>{pct(r['reward'])}</b></td><td class="n">{r['met']} of {r['n']}</td><td class="n">{r['core_failed']} of {r['core']}</td><td class="n">{len(r['steps'])}</td><td class="n">{max(1, round(r['secs'] / 60))}</td>
<td><a href="{X}#/r/{r['id']}/0">Replay</a> <a href="{X}#/r/{r['id']}/result">Result</a></td></tr>""" for r in runs)
        cut = {1: "a quarter", 2: "almost half"}.get(main["core_failed"], "about two thirds")
        said = (("We ran two releases of the same model. The newer one" if len(runs) > 1 else "It") + f" met {main['met']} of {main['n']} checks, worth {pct(main['share'])} of the marks. " +
                (f"Missing {word(main['core_failed'])} core check{'' if main['core_failed'] == 1 else 's'} then cut the score by {cut}, to {pct(main['reward'])}." if main["core_failed"] else "It missed no core check, so nothing was taken off."))
        lost = sorted((c for c in world["rubric"] if not {v["id"]: v for v in main["verdicts"]}[c["id"]]["met"]), key=lambda c: (not c["core"], -c["share"]))[:3]
        misses = "".join(f'<li class="nope">{"<b>Core</b> " if c["core"] else ""}{esc(c["text"])}</li>' for c in lost)
        page1 = next((o for o in main["outputs"] if o["kind"] == "pages"), None)
        sheet = (f'<a class="paper" href="{X}#/r/{main["id"]}/result"><img src="{X}data/img/{page1["sha"]}-1.webp" alt="First page of what the model handed in" width="{page1["w"]}" height="{page1["h"]}" loading="lazy"></a>' if page1 else "")
        result = f"""<section id="run"><h2>What the model did</h2>
<p class="lead">{said}</p>
<div class="scroll"><table><thead><tr><th>Model</th><th class="n">Score</th><th class="n">Checks met</th><th class="n">Core missed</th><th class="n">Turns</th><th class="n">Minutes</th><th></th></tr></thead><tbody>{body}</tbody></table></div>
<div class="{'handed' if sheet else ''}">{sheet}<div><h3>{'The costliest things it missed' if len(lost) > 1 else 'What it missed'}</h3><ul class="checks">{misses}</ul>
<p class="actions"><a class="btn quiet" href="{X}#/r/{main['id']}/result">See what it handed in</a>{f'<a href="{X}#/c/{w["id"]}">Compare the two releases</a>' if len(runs) > 1 else ''}</p></div></div></section>"""
    else:
        result = """<section id="run"><h2>What the model did</h2><p class="lead">We haven't run this task yet, so there's no replay. You can still explore the files and read how it would be marked, or <a href="../">pick a task we have run</a>.</p></section>"""
    others = "".join(f'<li><a href="../{s["id"]}/">{esc(s["title"])}</a>{score_tag(s, ran)}</li>' for s in siblings)
    trap = f"<p><b>The easy mistake.</b> {esc(w['trap'])}</p>" if w.get("trap") else ""
    marked = checks(world, runs)
    ask = "".join(f"<p>{esc(p)}</p>" for p in re.split(r"\n\s*\n", w["prompt"].strip()))
    body = f"""<div class="in task">
<p class="crumb"><a href="../">All 100 tasks</a></p>
<h1>{esc(w['title'])}</h1>
<p class="lead">{esc(w['ask'])}</p>
<p class="actions">{go}<a href="#marking">See how it's marked</a></p>
<dl class="facts six">{''.join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in facts)}</dl>

<section class="split"><div><h2>What the model was asked</h2><p>This is the whole message, word for word. The model gets this, the files and some tools. There's nobody to ask.</p></div><blockquote class="ask">{ask}</blockquote></section>

<section class="split"><div><h2>What makes it hard</h2><p>The model isn't told any of this. Spotting it is the test.</p></div><div class="catch"><p>{esc(w['catch'])}</p>{trap}</div></section>

<section><h2>What it had to work with</h2><div class="split top"><div class="depts" role="img" aria-label="{len(files)} files in {plural(ndept, 'department')}. The marking rests on {len(evidence) or 'files the benchmark does not name'}.">{rows}{'<p class="note"><i class="ev"></i>Files the marking rests on</p>' if evidence else ''}</div>
<div>{evidence_html}<p class="actions"><a class="btn quiet" href="{here}">Open the files</a></p></div></div></section>

{result}

<section id="marking"><h2>How it's marked</h2>
<p class="lead">A professional in the field wrote these {w['n_criteria']} checks, and the model never sees them. The percentages are each check's share of the marks. The core ones decide whether the work is usable: missing one cuts the whole score by a quarter, two by almost half, three or more by about two thirds.{" Open a check to read more about it." if "<details>" in marked else ""}</p>
<div class="marking{' two-runs' if len(runs) > 1 else '' if runs else ' none'}">{marked}</div></section>

{f'<section><h2>Other tasks at {esc(co_row["name"])}</h2><ul class="others">{others}</ul></section>' if others else ''}
<p class="pn"><a href="../{prev['id']}/">Previous: {esc(prev['title'])}</a><a href="../{nxt['id']}/">Next: {esc(nxt['title'])}</a></p>
<p class="note">The task, its files and its checks are from <a href="https://huggingface.co/datasets/mercor/apex-agents-pro">Mercor's dataset</a>, shared under <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. The company is made up. The title, the summary and “What makes it hard” are ours{', and so are the runs' if runs else ''}.</p>
</div>"""
    return body


def row(w, name, score, up=""):
    tag = f'<span class="score">{pct(score)}<small>scored</small></span>' if score is not None else '<span class="score none">Not run yet</span>'
    return f'<li data-f="{esc(w["domain"])}" data-r="{int(score is not None)}"><div><h3><a href="{up}{w["id"]}/">{esc(w["title"])}</a></h3><p>{esc(w["ask"])}</p><p class="note">{esc(name)}, {esc(w["domain"].lower() if w["domain"] != "Sales & RevOps" else "sales & RevOps")}</p></div>{tag}</li>'


def list_page(tasks, names, ran, others):
    first = [w for w in tasks if w["id"] in ran]
    rows = "".join(row(w, names[w["id"]], ran.get(w["id"])) for w in first + [w for w in tasks if w["id"] not in ran])
    fields = "".join(f"<option>{esc(f)}</option>" for f in sorted({w["domain"] for w in tasks}))
    return f"""<div class="in">
<p class="crumb"><a href="../">APEX-Agents-Pro</a></p>
<h1>All {len(tasks)} tasks</h1>
<p class="lead">Each one is a piece of office work at a made-up company. Open a task to read what was asked, what makes it hard, which files hold the answer and how it's marked. For the {len(first)} we've run, you can also see what the model did.</p>
<p class="actions"><a class="btn quiet" href="../explorer/">Explore the {len(set(names.values()))} companies instead</a></p>
<div class="filters"><label>Field <select id="f"><option value="">All ten</option>{fields}</select></label><label class="tick"><input type="checkbox" id="r"> Only tasks we've run</label><input type="search" id="q" placeholder="Search tasks" aria-label="Search tasks"><span id="n" role="status"></span></div>
<ul class="tasks" id="tasks">{rows}</ul>
<p id="none" hidden>No task matches. Try a shorter word or a different field.</p>
<section><h2>Tasks in the other benchmarks</h2><p>These open in each benchmark's own explorer.</p><ul class="others">{others}</ul></section>
</div>
<script>
const $ = i => document.getElementById(i), items = [...$('tasks').children];
function draw() {{
  const f = $('f').value, r = $('r').checked, q = $('q').value.trim().toLowerCase(); let n = 0;
  for (const x of items) {{ x.hidden = !((!f || x.dataset.f === f) && (!r || x.dataset.r === '1') && (!q || x.textContent.toLowerCase().includes(q))); n += !x.hidden; }}
  $('n').textContent = n === items.length ? '' : `${{n}} shown`; $('none').hidden = n > 0;
}}
$('f').onchange = $('r').onchange = $('q').oninput = draw; draw();
</script>"""


def build(root, load, page, dst, benchmarks):
    """Writes <dst>/tasks/. Returns {task id: main score} and the tasks, for the landing page."""
    data = root / SLUG / "viewer/data"
    idx = load(data / "index.json")
    models = {m["id"]: m for m in idx["models"]}
    order = list(models)
    by_id = {w["id"]: w for w in idx["worlds"]}
    cos = {c["slug"]: load(data / f"co/{c['slug']}.json") for c in idx["companies"]}
    home = {t: c for c in idx["companies"] for t in c["tasks"]}
    runs = {}
    for r in sorted(idx["runs"], key=lambda r: order.index(r["model"])):
        full = load(data / f"runs/{r['id']}.json")
        for o in full["outputs"]:
            if o["kind"] == "pages": o |= {k: load(data / f"files/{o['sha']}.json")["pages"][0][k] for k in ("w", "h")}
        runs.setdefault(r["world"], []).append(full)
    ran = {t: rs[0]["reward"] for t, rs in runs.items()}
    tasks = [by_id[t] for c in idx["companies"] for t in c["tasks"]]
    assert len(tasks) == len(by_id) == 100, "tasks missing from a company"
    robots = '<meta name="robots" content="noindex, noarchive">\n'
    for i, w in enumerate(tasks):
        c = home[w["id"]]
        assert tuple(w["caps"]) == (1.0, 0.75, 0.55, 0.35), f"{w['id']}: the page's words about core checks don't fit"
        body = task_page(w, load(data / f"worlds/{w['id']}.json"), c, cos[c["slug"]], runs.get(w["id"], []), models,
                         tasks[i - 1], tasks[(i + 1) % len(tasks)], [by_id[t] for t in c["tasks"] if t != w["id"]], ran)
        out = dst / "tasks" / w["id"] / "index.html"
        out.parent.mkdir(parents=True)
        out.write_text(page(f"{w['title']} An AI benchmark task, opened up" if w["title"].endswith("?") else f"{w['title']}: an AI benchmark task, opened up", w["ask"], body, 3, "tasks", robots))
    others = "".join(f'<li><a href="../../{b["slug"]}/explorer/{b.get("task_list", "")}">{esc(b["name"])}</a><span>{b["tasks"]} tasks</span></li>' for b in benchmarks if b["slug"] != SLUG)
    names = {t: c["name"] for t, c in home.items()}
    (dst / "tasks/index.html").write_text(page("All 100 APEX-Agents-Pro tasks", "Browse 100 real tasks from an AI benchmark: what was asked, what makes it hard, and how it's marked.", list_page(tasks, names, ran, others), 2, "tasks", robots))
    return [(w, names[w["id"]], ran[w["id"]]) for w in tasks if w["id"] in ran]
