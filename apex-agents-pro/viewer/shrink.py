"""Smaller copies of the page images for the website: viewer/data/img -> viewer/cache/small. Skips ones already made.
uv run --no-project --with pillow python viewer/shrink.py"""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image

V = Path(__file__).parent
SRC, DST = V / "data/img", V / "cache/small"


def one(f):
    out = DST / f.name
    if out.exists():
        return
    im = Image.open(f).convert("RGB")
    if im.width > 760:
        im = im.resize((760, round(im.height * 760 / im.width)), Image.LANCZOS)
    tmp = out.with_suffix(".tmp")
    im.save(tmp, "webp", quality=40, method=5)
    tmp.rename(out)


if __name__ == "__main__":
    DST.mkdir(parents=True, exist_ok=True)
    fs = sorted(SRC.glob("*.webp"))
    with ProcessPoolExecutor(5) as ex:
        list(ex.map(one, fs, chunksize=40))
    keep = {f.name for f in fs}
    for f in DST.glob("*.webp"):
        if f.name not in keep:
            f.unlink()
    print(len(fs), "images,", round(sum(f.stat().st_size for f in DST.glob("*.webp")) / 1e6), "MB")
