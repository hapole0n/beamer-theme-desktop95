# Generuje grafiki/pixicons.tex: ikony pikselowe 12×12 jako makra TikZ.
# Użycie w LaTeX: \pixicon{nazwa}{rozmiar piksela}{kolor}, np. \pixicon{arm}{0.45mm}{rink}
# Uruchom w wynik/: python grafiki/pixicons.py
ICONS = {
"arm": """
.........X.X
........XX.X
.......XXXX.
......XX....
.....XX.....
....XX......
...XXX......
...XX.......
...XX.......
..XXXX......
.XXXXXX.....
XXXXXXXX....""",
"bin": """
....XXXX....
XXXXXXXXXXXX
............
.XXXXXXXXXX.
.X.X.XX.X.X.
.X.X.XX.X.X.
.X.X.XX.X.X.
.X.X.XX.X.X.
.X.X.XX.X.X.
.X.X.XX.X.X.
.XXXXXXXXXX.
............""",
"box": """
............
...XXXXXX...
..X..XX..X..
.X...XX...X.
XXXXXXXXXXXX
X....XX....X
X....XX....X
X..........X
X..........X
X..........X
XXXXXXXXXXXX
............""",
"factory": """
............
XX..........
XX..........
XX...X...X..
XX..XX..XX..
XX.XXX.XXX..
XXXXXXXXXXXX
XXXXXXXXXXXX
XX.XX.XX.XXX
XX.XX.XX.XXX
XXXXXXXXXXXX
XXXXXXXXXXXX""",
"flask": """
...XXXXXX...
....X..X....
....X..X....
....X..X....
...X....X...
...X....X...
..X......X..
..XXXXXXXX..
.XXXXXXXXXX.
.XXXXXXXXXX.
XXXXXXXXXXXX
.XXXXXXXXXX.""",
"clipboard": """
....XXXX....
.XXX....XXX.
.X..XXXX..X.
.X........X.
.X.XXXXXX.X.
.X........X.
.X.XXXXXX.X.
.X........X.
.X.XXXX...X.
.X........X.
.XXXXXXXXXX.
............""",
"question": """
...XXXXXX...
..XX....XX..
..XX....XX..
........XX..
.......XX...
.....XXX....
.....XX.....
.....XX.....
............
.....XX.....
.....XX.....
............""",
"mail": """
............
............
XXXXXXXXXXXX
XX........XX
X.X......X.X
X..X....X..X
X...X..X...X
X....XX....X
X..........X
X..........X
XXXXXXXXXXXX
............""",
"linkedin": """
XXXXXXXXXXXX
X..XXXXXXXXX
X..XXXXXXXXX
XXXXXXXXXXXX
X..X.....XXX
X..X..XX..XX
X..X..XX..XX
X..X..XX..XX
X..X..XX..XX
X..X..XX..XX
X..X..XX..XX
XXXXXXXXXXXX""",
"camera": """
............
....XXXX....
XXXXXXXXXXXX
X..........X
X...XXXX...X
X..X....X..X
X..X....X..X
X..X....X..X
X...XXXX...X
X..........X
XXXXXXXXXXXX
............""",
"chip": """
..X.X.X.X...
..X.X.X.X...
XXXXXXXXXXX.
.X........X.
XX.XXXXX..XX
.X.X...X..X.
XX.X...X..XX
.X.XXXXX..X.
XX........XX
.XXXXXXXXXX.
..X.X.X.X...
..X.X.X.X...""",
}

out = ["% wygenerowane przez grafiki/pixicons.py — nie edytować ręcznie"]
for name, art in ICONS.items():
    rows = [r for r in art.strip("\n").split("\n")]
    cells = []
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == "X":
                cells.append(f"({x},{len(rows)-1-y}) rectangle ++(1,1)")
    out.append(r"\expandafter\def\csname pix@%s\endcsname{%s}" % (name, " ".join(cells)))
out.append(r"""\newcommand{\pixicon}[3]{%
  \tikz[x=#2,y=#2,baseline=0.15em]{\path (0,0) rectangle (12,12);\fill[#3] \csname pix@#1\endcsname;}}""")
open("grafiki/pixicons.tex", "w", encoding="utf-8").write("\n".join(out) + "\n")
print("ikon:", len(ICONS))
