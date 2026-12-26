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
    assert pages(pdf) == 10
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


# ---- since 1.1.0: schemes, proportions, long titles, gallery, archive ----
SCHEMES = {n: {k: tuple(map(int, v.split(","))) for k, v in re.findall(r"(\w+)=([\d,]+)", body)}
           for n, body in re.findall(r"\\dnfscheme\{(\w+)\}\{%[^\n]*\n(.*?)\}\n", (ROOT / "tex" / "beamercolorthemedesktop95.sty").read_text(), re.DOTALL)}
MINI = r"""\documentclass[aspectratio=%s]{beamer}
\usetheme[%s]{desktop95}
\title{Mini}\author{Me}
\begin{document}
%s
\end{document}
"""


def mini(out: Path, body: str, options="", ratio=169, engine="xelatex", runs=1):
    out.mkdir(parents=True, exist_ok=True)
    (out / "mini.tex").write_text(MINI % (ratio, options, body))
    return build(out / "mini.tex", out, engine, runs=runs)


def contrast(a, b) -> float:
    """Contrast of two colours as in WCAG 2.1, from 1 to 21."""
    def light(c):
        r, g, b = ((v / 255 / 12.92) if v / 255 <= 0.03928 else ((v / 255 + 0.055) / 1.055) ** 2.4 for v in c)
        return 0.2126 * r + 0.7152 * g + 0.0722 * b
    lo, hi = sorted((light(a), light(b)))
    return (hi + 0.05) / (lo + 0.05)


@pytest.mark.parametrize("name", SCHEMES)
def test_scheme_can_be_read(name):
    """Letters on windows, fields and title bars have a contrast of at least 4.5, the value WCAG AA asks for."""
    c = SCHEMES[name]
    assert len(c) == 16
    pairs = [("ink", "face"), ("ink", "field"), ("ink", "tip"), ("bartext", "bar"), *((a, b) for a in ("bar", "red", "green") for b in ("face", "field")), ("blue", "field")]
    assert {p: round(contrast(c[p[0]], c[p[1]]), 2) for p in pairs if contrast(c[p[0]], c[p[1]]) < 4.5} == {}


@pytest.mark.parametrize(("name", "ratio"), [*((n, 169) for n in SCHEMES), ("teal", 43), ("teal", 1610)])
def test_scheme_on_the_slide(name, ratio, tmp_path):
    pdf, _ = mini(tmp_path, r"\begin{frame}{T}\end{frame}", f"scheme={name}", ratio)
    im, c = pixels(pdf, 1, 254), SCHEMES[name]
    assert im.getpixel((8, im.height // 2)) == c["desk"]
    assert im.getpixel((im.width // 2, 45)) == c["bar"]
    assert im.getpixel((im.width // 2, im.height // 2)) == c["face"]
    assert im.getpixel((im.width - 8, im.height // 2)) == c["desk"]


def test_scheme_changes_between_slides(tmp_path):
    own = r"\dnfscheme{mint}{desk=20,90,70;bar=0,96,72}\dnfusescheme{mint}"
    pdf, _ = mini(tmp_path, r"\begin{frame}{A}\end{frame}\dnfusescheme{dark}\begin{frame}{B}\end{frame}" + own + r"\begin{frame}{C}\end{frame}")
    assert [pixels(pdf, p, 254).getpixel((8, 400)) for p in (1, 2, 3)] == [(0, 128, 128), SCHEMES["dark"]["desk"], (20, 90, 70)]


def test_unknown_scheme_is_an_error(tmp_path):
    with pytest.raises(AssertionError, match="Unknown scheme"):
        mini(tmp_path, r"\begin{frame}{A}\end{frame}", "scheme=pink")


@pytest.mark.parametrize("ratio", [169, 43])
def test_long_title_stays_left_of_the_buttons(ratio, tmp_path):
    title = "A title that is much longer than anybody should ever write on one slide of a talk" if ratio == 169 else "A title that is too long for the narrow window of an old projector"
    pdf, _ = mini(tmp_path, rf"\begin{{frame}}{{{title}}}\end{{frame}}", ratio=ratio)
    im = pixels(pdf, 1, 254)
    strip = im.crop((im.width - 262, 32, im.width - 238, 78))  # just before the first button
    assert {c for _, c in strip.getcolors()} == {(0, 0, 128)}
    assert title in " ".join(subprocess.run(["pdftotext", str(pdf), "-"], capture_output=True, text=True, check=True).stdout.split())


def test_demo_in_4_to_3(tmp_path):
    tex = tmp_path / "demo43.tex"
    tex.write_text((ROOT / "examples" / "demo.tex").read_text().replace("aspectratio=169", "aspectratio=43"))
    pdf, log = build(tex, tmp_path)
    assert pages(pdf) == 13
    assert not [x for x in re.findall(r"Overfull \\[hv]box \((\d+\.\d+)pt", log) if float(x) >= 3]


def test_cebularz_talk(tmp_path):
    pdf, log = build(ROOT / "examples" / "cebularz.tex", tmp_path)
    assert pages(pdf) == 6
    assert "Overfull" not in log


def load(name: str):
    import importlib.util
    spec = importlib.util.spec_from_file_location(name, ROOT / "tools" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_code_of_the_gallery_compiles(tmp_path):
    """The code printed in the README is compiled as it is, and both languages print the same code."""
    g = load("make_gallery")
    codes = g.blocks(ROOT / "README.md")
    assert codes == g.blocks(ROOT / "README.pl.md")
    assert {p.stem for p in (ROOT / "docs" / "assets" / "gallery").glob("*.png")} == set(codes)
    (tmp_path / "gallery.tex").write_text(g.document(codes))
    pdf, _ = build(tmp_path / "gallery.tex", tmp_path, runs=1)
    assert pages(pdf) == len(codes) >= 8


@pytest.mark.parametrize("engine", ENGINES)
def test_archive_compiles_alone(engine, tmp_path):
    """The archive for Overleaf is unpacked into an empty folder and compiled there without any path."""
    import zipfile
    with zipfile.ZipFile(load("make_zip").main()) as z:
        z.extractall(tmp_path)
    env = {k: v for k, v in os.environ.items() if k != "TEXINPUTS"}
    p = subprocess.run([engine, "-interaction=nonstopmode", "-halt-on-error", "main.tex"], cwd=tmp_path, env=env, capture_output=True, text=True, errors="replace", check=False)
    assert p.returncode == 0, p.stdout[-1500:]
    assert pages(tmp_path / "main.pdf") == 3
