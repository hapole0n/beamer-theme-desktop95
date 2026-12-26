"""Writes tex/desktop95icons.sty: every pixel icon in two sizes as filled rectangles, one fill for each colour."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "style"))
from ikony import ICONS, icon
from ikony2 import ICONS2

NAMES = [n for n in [*ICONS, *ICONS2] if n != "camera_photo"]
NEW = {"cebularz", "humanoid", "capybara", "cup", "moon", "clock"}  # not in \pixelicons, so a slide that prints this list looks as in 1.0.0


def rectangles(im):
    """Greedy cover of equal pixels: the widest run first, then as far down as it repeats."""
    w, h = im.size
    px, done, out = im.load(), set(), {}
    for y in range(h):
        for x in range(w):
            c = px[x, y]
            if c[3] < 128 or (x, y) in done:
                continue
            x1 = x
            while x1 < w and px[x1, y] == c and (x1, y) not in done:
                x1 += 1
            y1 = y + 1
            while y1 < h and all(px[i, y1] == c and (i, y1) not in done for i in range(x, x1)):
                y1 += 1
            done.update((i, j) for i in range(x, x1) for j in range(y, y1))
            out.setdefault(c[:3], []).append((x, h - y1, x1 - x, y1 - y))
    return out


def macro(name, size):
    body = []
    for (r, g, b), rects in rectangles(icon(name, size)).items():
        body.append(f"\\dnf@c{{{r / 255:.3g}}}{{{g / 255:.3g}}}{{{b / 255:.3g}}}" + "".join(f"\\dnf@r{x},{y},{w},{h};" for x, y, w, h in rects) + "\\dnf@f")
    return f"\\@namedef{{dnf@icon@{name}@{size}}}{{%\n" + "%\n".join(body) + "}"


def main():
    head = r"""% Pixel icons, drawn by tools/make_icons.py. Use: \pixelicon[size in pixels]{name}
\ProvidesPackage{desktop95icons}[2026/12/26 v1.1.0 pixel icons]
\RequirePackage{pgf,etoolbox}
\providecommand{\dnfpx}{0.35mm}
\def\dnf@c#1#2#3{\pgfsys@color@rgb@fill{#1}{#2}{#3}}
\def\dnf@r#1,#2,#3,#4;{\pgfsys@rect{#1pt}{#2pt}{#3pt}{#4pt}}
\def\dnf@f{\pgfsys@fill}
\renewcommand{\pixelicon}[2][16]{%
  \begingroup
  \ifnum#1<20\def\dnf@grid{16}\else\def\dnf@grid{32}\fi
  \pgfmathsetmacro\dnf@s{#1*\dnfpx/\dnf@grid pt}%
  \pgfmathsetlengthmacro\dnf@w{#1*\dnfpx}%
  \raisebox{-0.22em}{\vbox to\dnf@w{\vfil\hbox to\dnf@w{\pgfsys@beginpicture\pgfsys@beginscope
  \pgfsys@transformcm{\dnf@s}{0}{0}{\dnf@s}{0pt}{0pt}%
  \csname dnf@icon@#2@\dnf@grid\endcsname
  \pgfsys@endscope\pgfsys@endpicture\hss}}}%
  \endgroup}
\newcommand{\pixelicons}{""" + ",".join(n for n in NAMES if n not in NEW) + "}\n\\newcommand{\\allpixelicons}{" + ",".join(NAMES) + "}\n"
    head += "\n".join(f"\\@namedef{{dnf@icon@{n}}}{{}}" for n in NAMES) + "\n"
    text = head + "\n".join(macro(n, s) for n in NAMES for s in (32, 16)) + "\n"
    out = ROOT / "tex" / "desktop95icons.sty"
    out.write_text(text, encoding="utf-8")
    print(len(NAMES), "icons,", len(text) // 1024, "KB")


if __name__ == "__main__":
    main()
