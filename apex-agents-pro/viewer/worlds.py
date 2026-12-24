"""One page per company: tasks at the same company share almost the same files, so the company is the world.

    python3 viewer/worlds.py        (also run at the end of build.py)

Reads viewer/data and writes co/<slug>.json (files by room, requests, evidence, what the runs opened),
text/<slug>.json (words inside each file, for search) and the "companies" list in index.json.
"""
import json, re
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
CAP = 30_000  # characters of one file kept for search
MAIL = re.compile(r"e-?mail|letter|correspondence|chat|thread|channel_export|memo(?![a-z])|notice|message|request_20|minutes", re.I)
CODE = {"doc": "d", "mail": "m", "sheet": "g", "slides": "p"}
load = lambda p: json.loads((DATA / p).read_text())


def dump(o, p):
    p = DATA / p; p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(o, ensure_ascii=False, separators=(",", ":")))


def kind(path):
    name, ext = path.rsplit("/", 1)[-1], path.rsplit(".", 1)[-1].lower()
    if ext in ("xlsx", "csv", "xls"): return "sheet"
    if ext == "pptx": return "slides"
    return "mail" if MAIL.search(name) or path.startswith(("Gmail/", "Email/", "Apps/Gmail", "Apps/Slack")) else "doc"


def tidy(x):
    return re.sub(r"-(?=[A-Z])|_", " ", x).replace("HexworthyLane", "Hexworthy Lane").replace("DataRoom", "Data Room")


def rooms(paths):
    """Departments, from the folders. A folder holding over a third of the files is split into its own subfolders."""
    todo, out = {"": list(paths)}, {}
    while todo:
        pre, ps = todo.popitem()
        kids = defaultdict(list)
        for p in ps:
            rest = p[len(pre):]
            kids[pre + rest.split("/")[0] + "/" if "/" in rest else None].append(p)
        loose = kids.pop(None, [])
        if pre and (len(ps) <= len(paths) * .36 or not kids or (loose and len(kids) < 2)): out[pre] = ps; continue
        if loose: out[pre + "*"] = loose
        for k, v in kids.items(): todo[k] = v
    ones = [k for k, v in out.items() if len(v) == 1]
    if len(ones) >= 3: out["*"] = sorted(sum((out.pop(k) for k in ones), out.pop("*", []) if "*" in out and "*" not in ones else []))
    res = []
    for k, v in sorted(out.items(), key=lambda kv: (kv[0] == "*", -len(kv[1]), kv[0])):
        parts = [tidy(x) for x in k.strip("*/").split("/") if x]
        res.append({"name": parts[-1] if parts else ("Other folders" if len(v) > 1 else "Top level"), "in": " / ".join(parts[:-1]) if len(parts) > 1 else "", "files": sorted(v)})
    return res


def words(sha):
    """[text of page or sheet, …]"""
    d = load(f"files/{sha}.json")
    if d["kind"] == "pages": t = [p["text"] for p in d["pages"]]
    elif d["kind"] == "sheets": t = [" | ".join(str(c) for r in s["rows"] for c in r if c not in (None, "")) for s in d["sheets"]]
    else: t = [d["text"]]
    out, left = [], CAP
    for x in t:
        x = re.sub(r"\s+", " ", x).strip()[:left]; left -= len(x); out.append(x)
    return out


def main():
    notes = json.loads((HERE / "worlds.json").read_text())
    ix = load("index.json")
    by = defaultdict(list)
    for w in ix["worlds"]: by[w["company"]].append(load(f"worlds/{w['id']}.json"))
    runs = defaultdict(list)
    for r in ix["runs"]: runs[r["world"]].append(r["id"])
    assert set(by) == set(notes), set(by) ^ set(notes)
    comp = []
    for c, ws in by.items():
        n = notes[c]; slug = n["slug"]
        shas, refs = defaultdict(dict), defaultdict(list)
        size = {}
        for w in ws:
            for f in w["files"]: shas[f["path"]][w["id"]] = f["sha"]; size[f["path"]] = f["n"]
            for p in {p for k in w["rubric"] for p in k["refs"]}: refs[p].append(w["id"])
        files = {}
        for p, m in shas.items():
            best = Counter(m.values()).most_common(1)[0][0]
            f = {"h": best, "k": kind(p), "n": size[p], "refs": [w["id"] for w in ws if w["id"] in refs[p]]}
            if alt := {t: h for t, h in m.items() if h != best}: f["alt"] = alt
            if len(m) < len(ws): f["only"] = sorted(m)
            files[p] = f
        start = []
        for s in n["start"]:
            hit = [p for p in files if p == s or p.endswith("/" + s)]
            assert len(hit) == 1, (slug, s, hit); start.append(hit[0])
        rs = rooms(files)
        assert sorted(p for r in rs for p in r["files"]) == sorted(files), slug
        opened = {r: sorted(load(f"runs/{r}.json")["first"]) for w in ws for r in runs[w["id"]]}
        dump({"slug": slug, "files": files, "rooms": rs, "start": start, "opened": opened, "apps": {w["id"]: w["apps_ref"] for w in ws if w.get("apps_ref")}}, f"co/{slug}.json")
        dump({p: words(f["h"]) for p, f in files.items()}, f"text/{slug}.json")
        comp.append({"slug": slug, "company": c, **{k: n[k] for k in ("name", "what", "brief")}, "as_of": ws[0]["as_of"], "tasks": [w["id"] for w in ws], "apps": sorted({a for w in ix["worlds"] if w["company"] == c for a in w["apps"]}),
                     "rooms": [[r["name"], "".join(CODE[files[p]["k"]] for p in r["files"])] for r in rs], "names": " ".join(p.rsplit("/", 1)[-1] for p in files)})
        assert len({w["as_of"] for w in ws}) == 1, slug
    ix["companies"] = sorted(comp, key=lambda c: (-len(c["tasks"]), c["name"]))
    dump(ix, "index.json")
    print(len(comp), "worlds;", round(sum(p.stat().st_size for p in (DATA / "text").glob("*")) / 1e6, 1), "MB of search text")


if __name__ == "__main__":
    main()
