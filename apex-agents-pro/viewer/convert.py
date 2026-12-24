"""Turn office files into something a browser can show: page images with text, or a grid of cells.

convert(paths) -> {sha: record}. Results are cached in viewer/cache/ by content hash, so a file that several
worlds share is converted and stored once.
  record: {"kind": "pages", "pages": [{"img": "<sha>-1.webp", "w":, "h":, "text":}]}
          {"kind": "sheets", "sheets": [{"name", "rows": [[cell, …]], "formulas": {"B7": "=…"}, "widths", "more"}]}
          {"kind": "text", "text", "more"}
"""
import csv, datetime, hashlib, io, json, os, re, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
CACHE = HERE / "cache"
IMG = CACHE / "img"
WIDTH, MAX_PAGES, MAX_ROWS, MAX_COLS, MAX_TEXT = 880, 40, 400, 40, 120_000


OFFICE_IMAGE = os.environ.get("OFFICE_IMAGE", "apexpro-smoke-main")
SKIP_OFFICE = os.environ.get("SKIP_OFFICE")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()[:16]


def cell(v):
    if v is None: return ""
    if isinstance(v, bool): return "TRUE" if v else "FALSE"
    if isinstance(v, float): return f"{v:.10g}"
    if isinstance(v, datetime.datetime): return v.strftime("%Y-%m-%d") if v.time() == datetime.time() else v.strftime("%Y-%m-%d %H:%M")
    return str(v)


def grid(rows):
    rows = [list(r)[:MAX_COLS] for r in rows]
    while rows and not any(rows[-1]): rows.pop()
    n = max((i + 1 for r in rows for i, v in enumerate(r) if v), default=0)
    return [r[:n] for r in rows]


def sheets(p):
    import openpyxl
    vals, forms = openpyxl.load_workbook(p, data_only=True), openpyxl.load_workbook(p)
    out = []
    for ws in vals.worksheets:
        rows = grid([cell(v) for v in r] for r in ws.iter_rows(max_row=min(ws.max_row, MAX_ROWS), values_only=True))
        f = {}
        for r in forms[ws.title].iter_rows(max_row=len(rows) or 1, max_col=MAX_COLS):
            for c in r:
                if isinstance(c.value, str) and c.value.startswith("="):
                    f[c.coordinate] = c.value
                    y, x = c.row - 1, c.column - 1
                    # A file written by code has formulas with no saved result: show the formula itself.
                    if y < len(rows) and x < len(rows[y]) and rows[y][x] == "": rows[y][x] = c.value
        out.append({"name": ws.title, "rows": rows, "formulas": f, "more": max(0, ws.max_row - MAX_ROWS), "hidden": ws.sheet_state != "visible"})
    return {"kind": "sheets", "sheets": out}


def text(p):
    t = p.read_bytes().decode("utf-8", "replace")
    if p.suffix.lower() == ".csv":
        rows = list(csv.reader(io.StringIO(t)))
        return {"kind": "sheets", "sheets": [{"name": p.stem, "rows": grid(rows[:MAX_ROWS]), "formulas": {}, "more": max(0, len(rows) - MAX_ROWS)}]}
    return {"kind": "text", "text": t[:MAX_TEXT], "more": max(0, len(t) - MAX_TEXT)}


def pages(pdf, h):
    from PIL import Image
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["pdftoppm", "-png", "-r", "110", "-l", str(MAX_PAGES), str(pdf), f"{d}/p"], check=True, capture_output=True)
        txt = subprocess.run(["pdftotext", "-layout", "-l", str(MAX_PAGES), str(pdf), "-"], capture_output=True).stdout.decode("utf-8", "replace").split("\f")
        out = []
        for i, f in enumerate(sorted(Path(d).glob("p*.png"))):
            im = Image.open(f).convert("RGB")
            if im.width > WIDTH: im = im.resize((WIDTH, round(im.height * WIDTH / im.width)), Image.LANCZOS)
            im.save(IMG / f"{h}-{i + 1}.webp", quality=48, method=4)
            out.append({"img": f"{h}-{i + 1}.webp", "w": im.width, "h": im.height, "text": re.sub(r"\n{3,}", "\n\n", txt[i] if i < len(txt) else "").rstrip()})
    return {"kind": "pages", "pages": out}


def to_pdf(items, d):
    """[(sha, path)] -> {sha: pdf}. Uses LibreOffice from a task image (built by any run), so none is needed on the Mac."""
    src = Path(d) / "in"; src.mkdir(); (Path(d) / "out").mkdir()
    for h, p in items: (src / f"{h}{p.suffix.lower()}").write_bytes(p.read_bytes())
    subprocess.run(["docker", "run", "--rm", "--entrypoint", "bash", "-v", f"{Path(d).resolve()}:/w", OFFICE_IMAGE, "-c",
                    "soffice --headless --convert-to pdf --outdir /w/out /w/in/* >/dev/null 2>&1"], check=True)
    return {h: Path(d) / "out" / f"{h}.pdf" for h, _ in items}


def convert(paths):
    IMG.mkdir(parents=True, exist_ok=True)
    todo, out = {}, {}
    for p in map(Path, paths):
        h = sha(p)
        c = CACHE / f"{h}.json"
        if c.exists(): out[h] = json.loads(c.read_text())
        else: todo[h] = p

    def save(h, rec):
        (CACHE / f"{h}.json").write_text(json.dumps(rec, ensure_ascii=False))
        out[h] = rec

    office = [(h, p) for h, p in todo.items() if p.suffix.lower() in (".docx", ".pptx", ".doc", ".ppt")]
    with tempfile.TemporaryDirectory() as d:
        pdfs = to_pdf(office, d) if office and not SKIP_OFFICE else {}
        pdfs |= {h: p for h, p in todo.items() if p.suffix.lower() == ".pdf"}
        with ThreadPoolExecutor(2) as ex:
            for h, rec in zip(pdfs, ex.map(lambda h: pages(pdfs[h], h) if pdfs[h].exists() else None, pdfs)):
                save(h, rec or {"kind": "text", "text": "(This file could not be converted for display.)", "more": 0})
    for h, p in todo.items():
        if h in out or (h, p) in office: continue
        s = p.suffix.lower()
        try:
            save(h, sheets(p) if s in (".xlsx", ".xlsm") else text(p))
        except Exception as e:
            save(h, {"kind": "text", "text": f"(This file could not be opened for display: {type(e).__name__})", "more": 0})
    return out


if __name__ == "__main__":
    import sys
    root = HERE.parent
    ts = [t for t in (root / "tasks.txt").read_text().split() if len(sys.argv) < 2 or t[5:13] in sys.argv[1:]]
    fs = [p for t in ts for p in (root / "dataset" / t / "environment/filesystem").rglob("*") if p.is_file()]
    r = convert(fs)
    print(len(fs), "files", len(r), "unique", sum(f.stat().st_size for f in IMG.iterdir()) / 1e6, "MB images")
