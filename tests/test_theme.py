"""Compiles the examples with three engines and looks at the result: errors, overfull boxes, pages, fonts, colours of single points."""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def works(engine: str) -> bool:
    """An installation where the engine cannot even make a plain beamer slide says nothing about the theme."""
    if not shutil.which(engine):
        return False
    with tempfile.TemporaryDirectory() as d:
        fonts = "" if engine == "pdflatex" else r"\usepackage{fontspec}"
        (Path(d) / "plain.tex").write_text(r"\documentclass{beamer}" + fonts + r"\begin{document}\begin{frame}{a}b\end{frame}\end{document}")
        return subprocess.run([engine, "-interaction=nonstopmode", "-halt-on-error", "plain.tex"], cwd=d, capture_output=True, check=False).returncode == 0


ENGINES = [e for e in ("xelatex", "lualatex", "pdflatex") if works(e)]


def build(tex: Path, out: Path, engine="xelatex", options=None, runs=2) -> tuple[Path, str]:
    out.mkdir(parents=True, exist_ok=True)
    env = {**os.environ, "TEXINPUTS": f".:{ROOT}/tex//:"}
    arg = f"\\def\\themeoptions{{{options}}}\\input{{{tex}}}" if options else str(tex)
    for _ in range(runs):
        p = subprocess.run([engine, "-interaction=nonstopmode", "-halt-on-error", f"-output-directory={out}", f"-jobname={tex.stem}", arg],
                           cwd=ROOT, env=env, capture_output=True, text=True, errors="replace", check=False)
        assert p.returncode == 0, "\n".join(re.findall(r"^! .*(?:\n.*){0,6}", p.stdout, re.MULTILINE))[:1500]
    return out / f"{tex.stem}.pdf", (out / f"{tex.stem}.log").read_text(errors="replace")


def pages(pdf: Path) -> int:
    return int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True, check=True).stdout)[1])


def pixels(pdf: Path, page: int, dpi=100):
    from PIL import Image
    base = pdf.with_suffix("")
    subprocess.run(["pdftoppm", "-r", str(dpi), "-f", str(page), "-l", str(page), "-singlefile", "-png", str(pdf), str(base)], check=True)
    return Image.open(base.with_suffix(".png")).convert("RGB")


@pytest.mark.parametrize("engine", ENGINES)
def test_template_compiles(engine, tmp_path):
    pdf, _ = build(ROOT / "examples" / "template.tex", tmp_path, engine)
    assert pages(pdf) == 3


def test_demo_has_no_overfull_boxes(tmp_path):
    pdf, log = build(ROOT / "examples" / "demo.tex", tmp_path)
    assert pages(pdf) == 13
    too_wide = [float(x) for x in re.findall(r"Overfull \\[hv]box \((\d+\.\d+)pt", log)]
    assert all(x < 3 for x in too_wide), too_wide


def test_manual_compiles(tmp_path):
    pdf, log = build(ROOT / "docs" / "manual.tex", tmp_path)
    assert pages(pdf) == 9
    assert not re.search(r"Overfull \\vbox", log)


def test_window_is_where_it_should_be(tmp_path):
    """The desktop is teal, the title bar navy, the window grey, the task bar has a white line on its upper edge."""
    pdf, _ = build(ROOT / "examples" / "template.tex", tmp_path)
    im = pixels(pdf, 2, 254)  # ten points to a millimetre
    w, h = im.size
    assert im.getpixel((8, h // 2)) == (0, 128, 128)
    assert im.getpixel((w // 2, 45)) == (0, 0, 128)
    assert im.getpixel((w // 2, h - 160)) == (192, 192, 192)
    assert im.getpixel((w // 2, h - 82 + 5)) == (255, 255, 255)


def test_colours_can_be_changed(tmp_path):
    pdf, _ = build(ROOT / "examples" / "demo.tex", tmp_path, options="desk=black,bar=red")
    im = pixels(pdf, 2, 254)
    assert im.getpixel((8, im.height // 2)) == (0, 0, 0)
    assert im.getpixel((im.width // 2, 45)) == (255, 0, 0)


def test_dark_variant(tmp_path):
    pdf, _ = build(ROOT / "examples" / "demo.tex", tmp_path, options="menu,dark")
    im = pixels(pdf, 2, 254)
    assert sum(im.getpixel((im.width // 2, im.height - 160))) < 250


def test_fonts_are_embedded(tmp_path):
    pdf, _ = build(ROOT / "examples" / "demo.tex", tmp_path)
    rows = subprocess.run(["pdffonts", str(pdf)], capture_output=True, text=True, check=True).stdout.splitlines()[2:]
    assert rows and all(re.search(r"\byes\s+(yes|no)\s+(yes|no)\s+\d+", r) for r in rows)
    assert any("Liberation" in r for r in rows) and any("VT323" in r for r in rows)


def test_every_icon_exists_in_both_sizes():
    text = (ROOT / "tex" / "desktop95icons.sty").read_text()
    names = re.search(r"\\newcommand\{\\pixelicons\}\{(.*?)\}", text)[1].split(",")
    assert len(names) >= 40
    for n in names:
        for size in (16, 32):
            m = re.search(rf"\\@namedef\{{dnf@icon@{re.escape(n)}@{size}\}}\{{%\n(.*?)\}}\n(?=\\@namedef|$)", text, re.DOTALL)
            assert m, (n, size)
            for x, y, w, h in re.findall(r"\\dnf@r(\d+),(\d+),(\d+),(\d+);", m[1]):
                assert int(x) + int(w) <= size and int(y) + int(h) <= size and int(w) > 0 and int(h) > 0
