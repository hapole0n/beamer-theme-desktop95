"""Pictures of the gallery. The code comes from README.md: a block after <!-- gallery: name --> is compiled and becomes docs/assets/gallery/name.png,
so a picture always shows what the code beside it makes."""
from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path

from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
FACE = (192, 192, 192)
HEAD = r"""\documentclass[aspectratio=169,11pt]{beamer}
\usepackage{pgfplots}\pgfplotsset{compat=1.18}
\usetheme{desktop95}
\setbeamercolor{background canvas}{bg=dnfface}
\setbeamersize{text margin left=30mm,text margin right=30mm}
\begin{document}
"""


def blocks(readme: Path) -> dict[str, str]:
    return dict(re.findall(r"<!-- gallery: (\w+) -->\n```latex\n(.*?)\n```", readme.read_text(encoding="utf-8"), re.DOTALL))


def document(codes: dict[str, str]) -> str:
    return HEAD + "".join(f"\\begin{{frame}}[plain,fragile]\n{c}\n\\end{{frame}}\n" for c in codes.values()) + "\\end{document}\n"


def crop(im: Image.Image, border: int = 24) -> Image.Image:
    """Cuts the empty grey above and below, the width stays the same for all pictures."""
    box = ImageChops.difference(im, Image.new("RGB", im.size, FACE)).getbbox()
    return im.crop((0, max(0, box[1] - border), im.width, min(im.height, box[3] + border)))


def main():
    codes = blocks(ROOT / "README.md")
    BUILD.mkdir(exist_ok=True)
    (BUILD / "gallery.tex").write_text(document(codes), encoding="utf-8")
    env = {**os.environ, "TEXINPUTS": f".:{ROOT}/tex//:"}
    subprocess.run(["xelatex", "-interaction=nonstopmode", "-halt-on-error", "-output-directory=build", "build/gallery.tex"], cwd=ROOT, env=env, check=True, stdout=subprocess.DEVNULL)
    out = ROOT / "docs" / "assets" / "gallery"
    out.mkdir(parents=True, exist_ok=True)
    for i, name in enumerate(codes, 1):
        subprocess.run(["pdftoppm", "-f", str(i), "-l", str(i), "-singlefile", "-r", "254", "-png", "build/gallery.pdf", str(BUILD / "_g")], cwd=ROOT, check=True)
        im = Image.open(BUILD / "_g.png").convert("RGB")
        im = im.crop((260, 4, im.width - 260, im.height - 4))  # half pixels at the edge of the paper
        crop(im).quantize(128, dither=Image.Dither.NONE).save(out / f"{name}.png", optimize=True)
        print(name, (out / f"{name}.png").stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
