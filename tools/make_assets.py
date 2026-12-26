"""Pictures of the README: the banner with an editor and growing slides, a film through the example talk, the icons, the variants.

Needs the PDFs from examples/variants.sh and build/manual.pdf, poppler, Pillow and numpy. gifsicle makes the files smaller."""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "style"))
import ikony
import ikony2
from okna import BLACK, GRAY, NAVY, WHITE, Box, Screen

OUT = ROOT / "docs" / "assets"
BUILD = ROOT / "build"


class Gif:
    """Collects frames as one byte per pixel with a common palette of at most 256 exact colours."""

    def __init__(self):
        self.index: dict[int, int] = {}
        self.frames: list[Image.Image] = []
        self.ms: list[int] = []

    def add(self, im: Image.Image, ms: int):
        a = np.asarray(im.convert("RGB")).astype(np.uint32)
        codes, inv = np.unique((a[..., 0] << 16) | (a[..., 1] << 8) | a[..., 2], return_inverse=True)
        ids = np.array([self.index.setdefault(int(c), len(self.index)) for c in codes])
        self.frames.append(Image.fromarray(ids[inv].reshape(a.shape[:2]).astype(np.uint8), "L"))
        self.ms.append(ms)

    def save(self, path: Path):
        if len(self.index) > 256:
            raise SystemExit(f"{path.name}: {len(self.index)} colours")
        pal = [v for c in self.index for v in (c >> 16, (c >> 8) & 255, c & 255)]
        ims = []
        for f in self.frames:
            p = Image.frombytes("P", f.size, f.tobytes())
            p.putpalette(pal + [0] * (768 - len(pal)))
            ims.append(p)
        ims[0].save(path, save_all=True, append_images=ims[1:], duration=self.ms, loop=0, optimize=False, disposal=1)
        if shutil.which("gifsicle"):
            subprocess.run(["gifsicle", "-O3", "--batch", str(path)], check=True)


def fixed_palette(desk=(0, 128, 128)) -> Image.Image:
    """Colours of the theme and of the icons, and the steps between letters and their backgrounds."""
    ink, white, face, navy = (0, 0, 0), (255, 255, 255), (192, 192, 192), (0, 0, 128)
    cols = [ink, white, face, navy, desk, (223, 223, 223), (128, 128, 128), (255, 255, 225), (46, 230, 110), (255, 128, 0),
            *{c[:3] for m in (ikony, ikony2) for c in vars(m).values() if isinstance(c, tuple) and len(c) == 4 and all(isinstance(v, int) for v in c)}]
    for a, b in ((ink, white), (ink, face), (navy, white), (navy, face), (ink, (255, 128, 0)), (ink, (46, 230, 110)), (desk, white), ((200, 24, 24), face), ((16, 82, 206), white), ((200, 24, 24), white)):
        cols += [tuple(round(x + (y - x) * k / 4) for x, y in zip(a, b)) for k in (1, 2, 3)]
    cols = list(dict.fromkeys(cols))
    p = Image.new("P", (1, 1))
    p.putpalette([v for c in cols for v in c] + list(cols[0]) * (256 - len(cols)))
    return p


def flat(im: Image.Image) -> Image.Image:
    return im.quantize(palette=fixed_palette(), dither=Image.Dither.NONE).convert("RGB")


def slide(name: str, page: int, w: int) -> Image.Image:
    """A page of a PDF with a fixed width."""
    p = BUILD / f"_{name}_{page}"
    subprocess.run(["pdftoppm", "-f", str(page), "-l", str(page), "-singlefile", "-scale-to-x", str(w * 4), "-scale-to-y", "-1", "-png", str(BUILD / f"{name}.pdf"), str(p)], check=True)
    im = Image.open(p.with_suffix(".png")).convert("RGB")
    p.with_suffix(".png").unlink()
    return im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)


CODE = [
    ("\\documentclass{beamer}", None), ("\\usetheme[menu]{desktop95}", None), ("\\title{How a car switches", None), ("       on a lamp}", None),
    ("\\begin{frame}{Setup}", None), ("  \\titlepage", None), ("\\end{frame}", 1), ("\\begin{frame}{Two wires}", None), ("  \\begin{window}{wiring}", None),
    ("\\end{frame}", 3), ("\\begin{terminal}{candump}", None), ("  (0.482) 210 [1] 00", None), ("\\end{terminal}", 5), ("\\begin{axis}[desktop95]", None), ("\\end{axis}", 7),
    ("\\begin{dialog}[question]", None), ("  {Lamp}{Yes,No}", None), ("\\end{dialog}", 8), ("\\shutdown{It is now safe", None), ("  to ask questions.}", 13),
]


def banner():
    base = Screen(840, 280)
    c = base.window(10, 10, 292, 236, "desktop95", "slides", active=False, menu=["File", "Edit", "View", "Help"], status=["LaTeX", "v1.0.0"])
    base.text(c.x + 14, c.y + 8, "desktop95", "h1", NAVY)
    base.lines(c.x + 14, c.y + 54, ["Beamer slides that look", "like a computer from 1995."], "lead", BLACK, 19)
    for i, (ic, t) in enumerate([("window", "every slide is a window"), ("info", "dialogs, terminals, charts"), ("folder", "47 pixel icons")]):
        base.icon(ic, c.x + 14, c.y + 104 + i * 21, 16)
        base.text(c.x + 38, c.y + 105 + i * 21, t, "ui")
    pw = 262
    gif = Gif()
    pics = {p: flat(slide("teal", p, pw * 2)) for _, p in CODE if p}
    ph = next(iter(pics.values())).height // 2
    done, page = [], None

    def frame(partial, cursor):
        s = base.copy()
        e = s.window(312, 10, 238, 236, "talk.tex", "notepad", active=True)
        s.sunken(Box(e.x, e.y, e.w, e.h))
        rows = (done + [partial])[-15:]
        for i, r in enumerate(rows):
            col = NAVY if r.lstrip().startswith("\\") else BLACK
            s.text(e.x + 6, e.y + 5 + i * 14, r, "mono", col)
        if cursor:
            r = rows[-1]
            x = e.x + 6 + s.width(r, "mono")
            s.rect(Box(x, e.y + 5 + (len(rows) - 1) * 14, 7, 13), BLACK)
        v = s.window(558, 30, pw + 14, ph + 51, "talk.pdf", "player", active=False, status=[f"slide {list(pics).index(page) + 1 if page else 0}", "XeLaTeX"])
        box = Box(v.x + 1, v.y + 1, v.w - 2, v.h - 2)
        s.sunken(box, GRAY)
        s.taskbar([("slides", "desktop95"), ("notepad", "talk.tex"), ("player", "talk.pdf")], "26.12.2026", active=1)
        big = s.big(2)
        if page:
            im = pics[page]
            big.paste(im, (2 * (box.x + 2) , 2 * (box.y + 2)))
        return big

    for text, show in CODE:
        for k in range(8, len(text) + 8, 8):
            gif.add(frame(text[:k], True), 110)
        done.append(text)
        if show:
            page = show
            gif.add(frame("", False), 2600 if show == 13 else 1500)
    gif.save(OUT / "banner.gif")


def through():
    gif = Gif()
    for p in range(1, 14):
        gif.add(flat(slide("teal", p, 840)), 700 if p in (9, 10) else 1700)
    gif.save(OUT / "talk.gif")


def icons():
    names = [n for n in (ROOT / "tex" / "desktop95icons.sty").read_text().split("\\newcommand{\\pixelicons}{")[1].split("}")[0].split(",")]
    per, cell = 12, 68
    rows = (len(names) + per - 1) // per
    s = Screen(per * cell + 12, rows * 62 + 40)
    for i, n in enumerate(names):
        s.desktop_icon(n, 6 + cell // 2 + (i % per) * cell, 10 + (i // per) * 62, n)
    s.taskbar([("folder", "icons")], f"{len(names)} icons", active=0)
    s.save(OUT / "icons.png")


def variants():
    w = 412
    cards = [("teal", 3), ("dark", 5), ("plum", 7), ("dark", 7)]
    ims = [slide(n, p, w * 2) for n, p in cards]
    h = ims[0].height
    sheet = Image.new("RGB", (2 * w * 2 + 16, 2 * h + 16), WHITE)
    for i, im in enumerate(ims):
        sheet.paste(im, ((i % 2) * (w * 2 + 16), (i // 2) * (h + 16)))
    sheet.quantize(200, method=Image.MEDIANCUT, dither=Image.Dither.NONE).save(OUT / "variants.png")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name in sys.argv[1:] or ["banner", "through", "icons", "variants"]:
        globals()[name]()
        print(name)
    for f in sorted(OUT.iterdir()):
        print(f.name, f.stat().st_size // 1024, "KB")
