"""Pictures of the README made from finished PDFs: a film through the example talk, the icons, the colour schemes.

Needs the PDFs from examples/variants.sh, poppler and Pillow. The film on the first screen is made by make_film.py, the gallery by make_gallery.py."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "style"))
from okna import Screen

OUT = ROOT / "docs" / "assets"
BUILD = ROOT / "build"


def slide(name: str, page: int, w: int) -> Image.Image:
    """A page of a PDF with a fixed width."""
    p = BUILD / f"_{name}_{page}"
    subprocess.run(["pdftoppm", "-f", str(page), "-l", str(page), "-singlefile", "-scale-to-x", str(w * 4), "-scale-to-y", "-1", "-png", str(BUILD / f"{name}.pdf"), str(p)], check=True)
    im = Image.open(p.with_suffix(".png")).convert("RGB")
    p.with_suffix(".png").unlink()
    return im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)


def through():
    """Every page of the example talk, 1280 pixels wide, without loss."""
    ims = [slide("teal", p, 1280) for p in range(1, 14)]
    ims[0].save(OUT / "talk.webp", save_all=True, append_images=ims[1:], duration=[900 if p in (9, 10) else 2200 for p in range(1, 14)], loop=0, lossless=True, quality=80, method=5)


def icons():
    names = [n for n in (ROOT / "tex" / "desktop95icons.sty").read_text().split("\\newcommand{\\allpixelicons}{")[1].split("}")[0].split(",")]
    per, cell = 12, 68
    rows = (len(names) + per - 1) // per
    s = Screen(per * cell + 12, rows * 62 + 40)
    for i, n in enumerate(names):
        s.desktop_icon(n, 6 + cell // 2 + (i % per) * cell, 10 + (i // per) * 62, n)
    s.taskbar([("folder", "icons")], f"{len(names)} icons", active=0)
    s.save(OUT / "icons.png")


def variants():
    """The four schemes, two by two, a different slide in each."""
    w = 824
    ims = [slide(n, p, w) for n, p in (("teal", 3), ("plum", 7), ("dark", 5), ("amber", 8))]
    h = ims[0].height
    sheet = Image.new("RGB", (2 * w + 16, 2 * h + 16), "white")
    for i, im in enumerate(ims):
        sheet.paste(im, ((i % 2) * (w + 16), (i // 2) * (h + 16)))
    sheet.save(OUT / "variants.png", optimize=True)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name in sys.argv[1:] or ["through", "icons", "variants"]:
        globals()[name]()
        print(name)
    for f in sorted(OUT.iterdir()):
        print(f.name, f.stat().st_size // 1024, "KB")
