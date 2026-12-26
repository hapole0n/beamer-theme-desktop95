"""Compiles the examples with every engine that works on this computer and looks at the result: errors, overfull boxes, pages, fonts, colours
of single points and of single words.

An engine that does not work is skipped, the summary gives its message (pytest -rs). With ENGINES_REQUIRED=xelatex,lualatex,pdflatex nothing
is skipped and its tests fail. CI does this."""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def trouble(engine: str) -> str:
    """Why the engine cannot even make a plain beamer slide here, empty when it can. Such an installation says nothing about the theme."""
    if not shutil.which(engine):
        return "not installed"
    with tempfile.TemporaryDirectory() as d:
        fonts = "" if engine == "pdflatex" else r"\usepackage{fontspec}"
        (Path(d) / "plain.tex").write_text(r"\documentclass{beamer}" + fonts + r"\begin{document}\begin{frame}{a}b\end{frame}\end{document}")
        p = subprocess.run([engine, "-interaction=nonstopmode", "-halt-on-error", "plain.tex"], cwd=d, capture_output=True, text=True, errors="replace", check=False)
    return "" if p.returncode == 0 else next(iter(re.findall(r".*not found.*|^! .*", p.stdout, re.MULTILINE)), "no message")


TROUBLE = {e: trouble(e) for e in ("xelatex", "lualatex", "pdflatex")}
REQUIRED = {e for e in os.environ.get("ENGINES_REQUIRED", "").split(",") if e}
assert REQUIRED <= set(TROUBLE), f"ENGINES_REQUIRED has an unknown engine: {REQUIRED - set(TROUBLE)}"
ENGINES = [pytest.param(e, marks=pytest.mark.skipif(bool(why) and e not in REQUIRED, reason=f"{e} does not work here: {why}")) for e, why in TROUBLE.items()]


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


def icon_names(macro: str) -> list[str]:
    return re.search(rf"\\newcommand\{{\\{macro}\}}\{{(.*?)\}}", (ROOT / "tex" / "desktop95icons.sty").read_text())[1].split(",")


def test_every_icon_exists_in_both_sizes():
    text = (ROOT / "tex" / "desktop95icons.sty").read_text()
    names = icon_names("allpixelicons")
    assert len(names) == len(set(names)) == 53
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
    pdf, _ = mini(tmp_path, r"\begin{frame}{T}x\end{frame}", f"scheme={name}", ratio)
    im, c = pixels(pdf, 1, 254), SCHEMES[name]
    assert im.getpixel((8, im.height // 2)) == c["desk"]
    assert im.getpixel((im.width // 2, 45)) == c["bar"]
    assert im.getpixel((im.width // 2, im.height // 2)) == c["face"]
    assert im.getpixel((im.width - 8, im.height // 2)) == c["desk"]


def words(pdf: Path, page: int) -> dict[str, tuple]:
    """Every printed word of a page with two colours: of its letters (the farthest from the ground) and of the ground (just before the word)."""
    out = subprocess.run(["pdftotext", "-bbox", "-f", str(page), "-l", str(page), str(pdf), "-"], capture_output=True, text=True, check=True).stdout
    im, seen = pixels(pdf, page, 254), {}
    for *box, word in re.findall(r'<word xMin="([\d.-]+)" yMin="([\d.-]+)" xMax="([\d.-]+)" yMax="([\d.-]+)">(.*?)</word>', out):
        x0, y0, x1, y1 = (float(v) * 254 / 72 for v in box)
        rim = (y1 - y0) / 5  # above and below the letters there can be the edge of a window
        top, bottom = int(y0 + rim), int(y1 - rim)
        ground = max(im.crop((int(x0) - 3, top, int(x0) - 1, bottom)).getcolors())[1]
        colours = im.crop((int(x0), top, int(x1) + 1, bottom)).getcolors(1 << 16)
        seen[word] = max((c for _, c in colours), key=lambda c, g=ground: sum((a - b) ** 2 for a, b in zip(c, g))), ground
    return seen


SLIDE = r"""\begin{frame}{Heading}
  plain {\color{red}\normalcolor normal} {\color{structure}structured} \alert{alerted}
  \begin{itemize}\item listed\end{itemize}
  \begin{block}{Caption}inside\end{block}
  \begin{field}sunken\end{field}
\end{frame}
"""
PARTS = {"Heading": ("bartext", "bar"), "plain": ("ink", "face"), "normal": ("ink", "face"), "structured": ("bar", "face"), "alerted": ("red", "face"),
         "listed": ("ink", "face"), "Caption": ("bartext", "bar"), "inside": ("ink", "face"), "sunken": ("ink", "field")}


def check_slide(pdf: Path, page: int, c: dict):
    """SLIDE has the colours of c: desktop, letters and grounds. All other words on the page, in the task bar too, can be read."""
    seen = words(pdf, page)
    assert {w: seen[w] for w in PARTS} == {w: (c[letters], c[ground]) for w, (letters, ground) in PARTS.items()}
    assert {w: colours for w, colours in seen.items() if contrast(*colours) < 4.5} == {}
    assert pixels(pdf, page, 254).getpixel((8, 400)) == c["desk"]


def own_scheme(readme: str) -> list[str]:
    r"""The lines of the example with \dnfusescheme."""
    return re.search(r"```latex\n(\\dnfusescheme\{.*?)\n```", (ROOT / readme).read_text(encoding="utf-8"), re.DOTALL)[1].splitlines()


def named(text: str) -> dict[str, tuple]:
    return {k: tuple(map(int, v.split(","))) for k, v in re.findall(r"(\w+)\s*=\s*([\d,]+)", text)}


@pytest.mark.parametrize("engine", ENGINES)
def test_scheme_changes_between_slides(engine, tmp_path):
    """The example of the README, word for word, with a slide before it and after each change. Colours that mint does not name are those of teal."""
    example = own_scheme("README.md")
    assert example == own_scheme("README.pl.md")
    assert set(example) <= {line.split("%")[0].strip() for line in (ROOT / "docs" / "manual.tex").read_text().splitlines()}
    pdf, _ = mini(tmp_path, SLIDE + "".join(line + "\n" + SLIDE * line.startswith(r"\dnfusescheme") for line in example), engine=engine)
    assert pages(pdf) == 3
    for page, colours in enumerate((SCHEMES["teal"], SCHEMES["dark"], SCHEMES["teal"] | named("".join(example))), 1):
        check_slide(pdf, page, colours)


def test_scheme_in_braces_and_with_spaces(tmp_path):
    """Braces end a scheme. Spaces, new lines and a semicolon at the end of a table do not matter, a scheme after the last slide adds no page."""
    table = "{ desk = 20,90,70 ;\n  face=200,214,206;\n bar=0,96,72 ; }"
    pdf, _ = mini(tmp_path, rf"\dnfscheme{{loose}}{table}\dnfusescheme{{loose}}" + SLIDE + r"{\dnfusescheme{dark}" + SLIDE + "}" + SLIDE + r"\dnfusescheme{plum}")
    assert pages(pdf) == 3
    loose = SCHEMES["teal"] | named(table)
    for page, colours in enumerate((loose, SCHEMES["dark"], loose), 1):
        check_slide(pdf, page, colours)


def test_unknown_scheme_is_an_error(tmp_path):
    with pytest.raises(AssertionError, match="Unknown scheme"):
        mini(tmp_path, r"\begin{frame}{A}x\end{frame}", "scheme=pink")


LONG = {169: "How the length of a frame on the bus depends on the data and why the lamp waits for less than 0.3 ms",
        43: "How the length of a frame on the bus depends on the data that a relay sends"}


@pytest.mark.parametrize("ratio", LONG)
def test_long_title_stays_left_of_the_buttons(ratio, tmp_path):
    r"""A title as long as the README allows ends before the first button. The second slide has the same title without \dnf@fit, there the same
    look has to find letters under the buttons, otherwise it would find nothing on the first slide either."""
    for readme, limits in (("README.md", r"about (\d+) characters in 16:9 and about (\d+) in 4:3"), ("README.pl.md", r"około (\d+) znaków w 16:9 i około (\d+) w 4:3")):
        assert re.search(limits, (ROOT / readme).read_text(encoding="utf-8")).groups() == tuple(str(len(t)) for t in LONG.values())
    frame = rf"\begin{{frame}}{{{LONG[ratio]}}}x\end{{frame}}"
    pdf, _ = mini(tmp_path, frame + r"\makeatletter\renewcommand{\dnf@fit}[2]{#2}\makeatother" + frame, ratio=ratio)

    def free(page):
        im = pixels(pdf, page, 254)  # the place of the title ends 22.75 mm before the edge of the paper, the first button begins 21.9 mm before it
        return {c for _, c in im.crop((im.width - 226, 32, im.width - 220, 78)).getcolors()} == {(0, 0, 128)}
    assert [free(1), free(2)] == [True, False]
    first = subprocess.run(["pdftotext", "-l", "1", str(pdf), "-"], capture_output=True, text=True, check=True).stdout
    assert LONG[ratio] in " ".join(first.split())


def test_page_with_all_icons_of_version_1_0_0(tmp_path):
    r"""The page of the old manual, word for word, still holds its 47 icons: \pixelicons stays as it was, \allpixelicons has the new ones too.
    pdftotext leaves out what lies beside the paper, so a row below the edge would be missing here."""
    page = r"""\begin{frame}[plain]
\centering
\foreach \n [count=\i] in \pixelicons {\desktopicon{\n}{\n}\hskip0.6mm\pgfmathtruncatemacro{\m}{mod(\i,10)}\ifnum\m=0 \par\vskip0.4mm\fi}
\end{frame}
"""
    pdf, _ = mini(tmp_path, page + page.replace("pixelicons", "allpixelicons"))
    assert len(icon_names("pixelicons")) == 47
    assert set(words(pdf, 1)) == set(icon_names("pixelicons")) < set(icon_names("allpixelicons"))
    assert not set(words(pdf, 2)) >= set(icon_names("allpixelicons"))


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
