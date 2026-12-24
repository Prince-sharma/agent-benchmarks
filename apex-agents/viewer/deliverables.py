"""What the agent left behind: compare the world before and after, and turn new or changed office files into plain text."""
import difflib, io, zipfile, zlib

SHOW = 40_000  # characters of text kept per file


def _xlsx(data):
    import openpyxl
    vals = openpyxl.load_workbook(io.BytesIO(data), data_only=True, read_only=True)
    out = {}
    for ws in vals.worksheets:
        rows = []
        for row in ws.iter_rows():
            for c in row:
                if c.value is not None:
                    v = c.value
                    rows.append((c.coordinate, f"{v:.6g}" if isinstance(v, float) else str(v)))
        out[ws.title] = dict(rows)
    return out


def _xlsx_text(cells):
    """Cells of one sheet, one row per line."""
    from openpyxl.utils.cell import coordinate_from_string, column_index_from_string
    rows = {}
    for k, v in cells.items():
        col, r = coordinate_from_string(k)
        rows.setdefault(r, []).append((column_index_from_string(col), v))
    return "\n".join(f"{r:>4}  " + " | ".join(v for _, v in sorted(rows[r])) for r in sorted(rows))


def _docx(data):
    import docx
    d = docx.Document(io.BytesIO(data))
    out = []
    for el in d.element.body.iterchildren():
        if el.tag.endswith("}p"):
            t = "".join(x.text or "" for x in el.iter() if x.tag.endswith("}t"))
            if t.strip():
                out.append(t)
        elif el.tag.endswith("}tbl"):
            for tr in (x for x in el.iter() if x.tag.endswith("}tr")):
                out.append(" | ".join("".join(t.text or "" for t in tc.iter() if t.tag.endswith("}t")) for tc in tr if tc.tag.endswith("}tc")))
    return out


def _pptx(data):
    import pptx
    out = []
    for i, s in enumerate(pptx.Presentation(io.BytesIO(data)).slides, 1):
        out.append(f"--- Slide {i} ---")
        for sh in s.shapes:
            if sh.has_text_frame and sh.text_frame.text.strip():
                out += [l for l in sh.text_frame.text.splitlines() if l.strip()]
            if getattr(sh, "has_table", False) and sh.has_table:
                out += [" | ".join(c.text for c in r.cells) for r in sh.table.rows]
    return out


def _diff(old, new):
    lines = [l for l in difflib.unified_diff(old, new, lineterm="", n=1) if not l.startswith(("---", "+++"))]
    return "\n".join("…" if l.startswith("@@") else l for l in lines)


def describe(name, new, old):
    """(kind of view, text). For edited files only the changed part is shown."""
    ext = name.rsplit(".", 1)[-1].lower()
    if ext in ("xlsx", "xlsm"):
        n, o = _xlsx(new), _xlsx(old) if old else {}
        parts = []
        for sheet, cells in n.items():
            changed = cells if sheet not in o else {k: v for k, v in cells.items() if o[sheet].get(k) != v}
            if changed:
                label = "" if not old else " (new sheet)" if sheet not in o else f" ({len(changed)} changed cells)"
                parts.append(f"=== {sheet}{label} ===\n{_xlsx_text(changed)}")
        return "\n\n".join(parts)
    if ext in ("docx", "pptx"):
        f = _docx if ext == "docx" else _pptx
        return _diff(f(old), f(new)) if old else "\n".join(f(new))
    if ext in ("txt", "md", "csv", "json", "py"):
        return new.decode("utf-8", "replace")[:6000]
    return ""


def changes(before, after, given=None):
    """New, changed and deleted files under filesystem/ (app databases are left out: opening them changes them).
    `given` maps names to the files that came with the task: they were there at the start too."""
    given = given or {}
    out = []
    with zipfile.ZipFile(before) as a, zipfile.ZipFile(after) as b:
        fs = lambda z: {i.filename: i for i in z.infolist() if not i.is_dir() and i.filename.startswith("filesystem/") and "/." not in i.filename and "__pycache__" not in i.filename}
        A, B = fs(a), fs(b)
        for n, i in B.items():
            old = given[n] if n in given else a.read(n) if n in A and A[n].CRC != i.CRC else None
            if (n in A and n not in given and old is None) or (old is not None and zlib.crc32(old) == i.CRC):
                continue
            try:
                text = describe(n, b.read(n), old)
            except Exception as e:
                text = f"(could not read this file: {type(e).__name__}: {e})"
            out.append({"path": n.removeprefix("filesystem/"), "new": old is None, "bytes": i.file_size,
                        "text": text[:SHOW], "cut": len(text) > SHOW})
        out += [{"path": n.removeprefix("filesystem/"), "deleted": True} for n in A if n not in B]
    return out
