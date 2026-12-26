"""The film at the top of the README: examples/cebularz.tex is typed on the left, on the right is what LaTeX makes of it.

A line that ends with %@ is a moment when the slide is compiled again. The text up to this line gets the missing \\end{...} and goes
through XeLaTeX twice, so every picture in the film is a real page of a real PDF. Pages are kept in build/film, a second run is quick."""
from __future__ import annotations

import hashlib
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "style"))
from okna import BLACK, NAVY, SHADOW, Box, Screen

WORK = ROOT / "build" / "film"
W, H = 840, 440              # units, one unit is two pixels
SLIDE_W, SLIDE_H = 480, 270  # units, the slide is rendered at 960 x 540 pixels
ROWS, STEP = 23, 14
GREEN = (16, 112, 48)


def closed(lines: list[str]) -> str:
    """The half-typed file with the missing ends of its environments."""
    text = "\n".join(lines)
    stack = []
    for kind, name in re.findall(r"\\(begin|end)\{(\w+)\}", text):
        if kind == "begin":
            stack.append(name)
        else:
            assert stack.pop() == name
    return text + "\n" + "\n".join(f"\\end{{{n}}}" for n in reversed(stack)) + "\n"


def page(source: str, number: int = 0) -> Image.Image:
    """Compiles and gives one page as a picture of the exact size, 0 is the last one."""
    WORK.mkdir(parents=True, exist_ok=True)
    style = b"".join(p.read_bytes() for p in sorted((ROOT / "tex").glob("*.sty")))
    name = hashlib.sha256(source.encode() + style).hexdigest()[:16]
    pdf = WORK / f"{name}.pdf"
    if not pdf.exists():
        (WORK / f"{name}.tex").write_text(source, encoding="utf-8")
        env = {**os.environ, "TEXINPUTS": f".:{ROOT}/tex//:"}
        for _ in range(2):
            r = subprocess.run(["xelatex", "-interaction=nonstopmode", "-halt-on-error", f"-output-directory={WORK}", str(WORK / f"{name}.tex")],
                               cwd=ROOT, env=env, capture_output=True, text=True, errors="replace", check=False)
            if r.returncode:
                pdf.unlink(missing_ok=True)
                raise SystemExit("\n".join(re.findall(r"^! .*(?:\n.*){0,6}", r.stdout, re.MULTILINE)))
    if not number:
        number = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True, check=True).stdout)[1])
    png = WORK / f"{name}_{number}"
    subprocess.run(["pdftoppm", "-f", str(number), "-l", str(number), "-singlefile", "-scale-to-x", "-1", "-scale-to-y", str(4 * SLIDE_H), "-png", str(pdf), str(png)], check=True)
    im = Image.open(png.with_suffix(".png")).convert("RGB")
    return im.resize((round(im.width * 2 * SLIDE_H / im.height), 2 * SLIDE_H), Image.LANCZOS)


def colour(row: str) -> list[tuple[str, tuple]]:
    """Commands navy, options and text black, names in braces green."""
    out = []
    for part in re.split(r"(\\[a-zA-Z]+\*?|\\\\|\{[^{}]*\})", row):
        if part.startswith("\\"):
            out.append((part, NAVY))
        elif part.startswith("{"):
            out.append((part, GREEN))
        elif part:
            out.append((part, BLACK))
    return out


class Film:
    """Frames as pictures with their time in milliseconds."""

    def __init__(self):
        self.frames: list[tuple[Image.Image, int]] = []
        s = Screen(W, H)
        self.edit = s.window(8, 8, 322, H - 28 - 14, "cebularz.tex", "notepad", active=True, menu=["File", "Edit", "Search", "Help"], status=["LaTeX", "examples/cebularz.tex"])
        s.sunken(self.edit)
        v = s.window(338, 8, SLIDE_W + 14, SLIDE_H + 51, "cebularz.pdf", "slides", active=False, status=["XeLaTeX", "every picture is a page of the PDF"])
        self.view = Box(v.x + 3, v.y + 2, SLIDE_W, SLIDE_H)
        s.sunken(Box(v.x + 1, v.y, SLIDE_W + 4, SLIDE_H + 4), SHADOW)
        n = s.window(338, SLIDE_H + 65, SLIDE_W + 14, 71, "Read me", "info", active=False)
        s.text(n.x + 8, n.y + 3, "desktop95", "h1", NAVY)
        s.text(n.x + 190, n.y + 5, "A beamer theme. Every slide is a", "lead", BLACK)
        s.text(n.x + 190, n.y + 23, "window on a computer from 1995.", "lead", BLACK)
        self.base = s

    def add(self, rows: list[str], picture: Image.Image | None, ms: int, at: int | None = None, first: int | None = None, label: str = "", busy: bool = False):
        """rows: the typed text, at: row with the cursor (the last one when None), first: number of the first visible row."""
        s = self.base.copy()
        at = len(rows) - 1 if at is None else at
        first = max(0, len(rows) - ROWS) if first is None else first
        s.rect(Box(self.edit.x + 2, self.edit.y + 4 + (at - first) * STEP, self.edit.w - 4, STEP), (232, 238, 250))
        for i, row in enumerate(rows[first:first + ROWS]):
            x, y = self.edit.x + 6, self.edit.y + 4 + i * STEP
            for part, c in colour(row):
                s.text(x, y, part, "mono", c)
                x += s.width(part, "mono")
            if first + i == at:
                s.rect(Box(x + 1, y + 1, 7, 12), BLACK)
        s.taskbar([("notepad", "cebularz.tex"), ("slides", "cebularz.pdf"), ("info", "Read me")], label or ("compiling" if busy else "26.12.2026"), active=0)
        big = s.big(2)
        if picture:
            big.paste(picture, (2 * self.view.x + (2 * SLIDE_W - picture.width) // 2, 2 * self.view.y))
        self.frames.append((big, ms))

    def save(self, name: str):
        """Lossless WebP, so letters and pixels stay sharp. The same frames as a list for ffmpeg, for the mp4."""
        out = ROOT / "docs" / "assets" / f"{name}.webp"
        ims, ms = zip(*self.frames)
        ims[0].save(out, save_all=True, append_images=ims[1:], duration=ms, loop=0, lossless=True, quality=60, method=4, minimize_size=False, kmin=30, kmax=60)
        print(out.name, len(ims), "frames,", sum(ms) / 1000, "s,", out.stat().st_size // 1024, "KB")
        still = WORK / name
        still.mkdir(exist_ok=True)
        for i, im in enumerate(ims):
            im.save(still / f"{i:04d}.png", compress_level=1)
        rows = "".join(f"file '{still / f'{i:04d}.png'}'\nduration {t / 1000}\n" for i, t in enumerate(ms))
        (still / "list.txt").write_text(rows + f"file '{still / f'{len(ims) - 1:04d}.png'}'\n")


def film():
    raw = (ROOT / "examples" / "cebularz.tex").read_text(encoding="utf-8").rstrip("\n").split("\n")
    lines = [re.sub(r"\s*%@$", "", r) for r in raw]
    stops = [i for i, r in enumerate(raw) if r.endswith("%@")]
    assert max(map(len, lines)) <= 43, "a line is too long for the editor"
    use = next(i for i, r in enumerate(lines) if "\\usetheme" in r)
    changes = [("scheme=plum", 169, "plum"), ("scheme=dark", 169, "dark"), ("scheme=amber", 169, "amber"), ("scheme=dark", 43, "4:3"), ("", 169, "teal")]
    talks = {}
    for opt, ratio, label in changes:
        rows = list(lines)
        rows[use] = "\\usetheme[menu" + ("," + opt if opt else "") + "]{desktop95}"
        rows[0] = rows[0].replace("169", str(ratio))
        talks[label] = rows
    with ThreadPoolExecutor(2) as pool:
        parts = list(pool.map(lambda i: page(closed(lines[:i + 1])), stops))
        shows = dict(zip(talks, pool.map(lambda r: [page("\n".join(r) + "\n", n) for n in (4, 5)], talks.values())))

    f = Film()
    picture = None
    f.add([""], None, 500)
    for i, line in enumerate(lines):
        shown = lines[:i]
        step = 7 if len(line) > 14 else 14
        for k in range(step, len(line) + step, step):
            if k >= len(line) and i not in stops:
                break
            f.add([*shown, line[:k]], picture, 60)
        f.add([*shown, line], picture, 60)
        if i in stops:
            f.add([*shown, line], picture, 180, busy=True)
            picture = parts[stops.index(i)]
            last_of_frame = "\\end{frame}" in "".join(lines[i + 1:i + 4])
            f.add([*shown, line], picture, 1700 if last_of_frame or i in (stops[0], stops[-1]) else 750)
    before = lines
    for label, rows in talks.items():
        at = 0 if rows[0] != before[0] else use
        for k in (len(rows[at]) - 12, len(rows[at])):
            typed = list(rows)
            typed[at] = rows[at][:k]
            f.add(typed, picture, 160, at=at, first=0)
        for picture in shows[label]:
            f.add(rows, picture, 1100, at=at, first=0, label=label)
        before = rows
    f.save("banner")


if __name__ == "__main__":
    film()
