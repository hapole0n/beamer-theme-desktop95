"""Writes build/desktop95-overleaf.zip: a project to upload to Overleaf or to unpack anywhere. The style files lie beside main.tex,
the fonts in fonts/, so no path has to be set. The compiler is chosen in Overleaf: Menu, Compiler, XeLaTeX."""
from __future__ import annotations

import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "build" / "desktop95-overleaf.zip"


def content() -> dict[str, bytes]:
    files = {"main.tex": ROOT / "examples" / "template.tex", "LICENSE": ROOT / "LICENSE"}
    files |= {p.name: p for p in sorted((ROOT / "tex").glob("*.sty"))}
    files |= {f"fonts/{p.name}": p for p in sorted((ROOT / "fonts").iterdir())}
    return {name: p.read_bytes() for name, p in files.items()}


def main() -> Path:
    OUT.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in content().items():
            z.writestr(zipfile.ZipInfo(name, (2026, 12, 26, 0, 0, 0)), data, zipfile.ZIP_DEFLATED)
    return OUT


if __name__ == "__main__":
    path = main()
    print(path.relative_to(ROOT), path.stat().st_size // 1024, "KB")
