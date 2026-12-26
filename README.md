**English** | [Polski](README.pl.md)

![A LaTeX file is typed on the left, the slides made from it appear on the right](docs/assets/banner.webp)

[![CI](https://github.com/hapole0n/beamer-theme-desktop95/actions/workflows/ci.yml/badge.svg)](https://github.com/hapole0n/beamer-theme-desktop95/actions/workflows/ci.yml)
[![Licence: MIT](https://img.shields.io/badge/licence-MIT-000080)](LICENSE)
[![LaTeX: beamer](https://img.shields.io/badge/LaTeX-beamer-008080)](https://ctan.org/pkg/beamer)

# desktop95

A beamer theme that looks like a computer desktop from the middle of the nineties. Every slide is a window with a title bar, the task bar at the bottom shows how far you are, blocks are small windows and alerts are messages with a sign. It has four colour schemes and 53 pixel icons. On every push CI compiles it with XeLaTeX, LuaLaTeX and pdfLaTeX.

The file in the film is [examples/cebularz.tex](examples/cebularz.tex) ([PDF](docs/cebularz.pdf)), a short talk about a flat bread from Lublin. Each slide on the right is a page that XeLaTeX made from the text typed up to that moment.

## Try it in three lines

```sh
git clone https://github.com/hapole0n/beamer-theme-desktop95
cd beamer-theme-desktop95
TEXINPUTS=.:tex//: xelatex examples/cebularz.tex
```

Run the last line twice, then the menu and the number of slides are right. For your own talk copy `tex/` and `fonts/` next to your file, start with the code below and compile it with the same command:

```latex
\documentclass[aspectratio=169]{beamer}
\usetheme[menu]{desktop95}
\title{My talk}
\author{Me}
\begin{document}
\begin{frame}{Setup}\titlepage\end{frame}
\begin{frame}{First window} Text \end{frame}
\shutdown{It is now safe to ask questions.}
\end{document}
```

**Overleaf:** `python tools/make_zip.py` writes `build/desktop95-overleaf.zip`. Upload it as a new project and choose XeLaTeX as the compiler. The style files lie beside `main.tex`, so there are no paths to set. The tests unpack this archive into an empty folder and compile it there with every engine they find. On Overleaf itself I have not tried it yet.

## A longer talk

![An example talk about the CAN bus, slide by slide](docs/assets/talk.webp)

[examples/demo.tex](examples/demo.tex) ([PDF](docs/demo.pdf)) uses all the parts of the theme. The [manual](docs/manual.pdf) is a talk made with the theme too.

## Gallery

Each picture is made from the code above it: [tools/make_gallery.py](tools/make_gallery.py) reads the blocks from this page and compiles them.

### Window and field
<!-- gallery: window -->
```latex
\begin{window}{Any title}
  Text or a picture.
  \begin{field}
    A white field for a table.
  \end{field}
\end{window}
```

<img src="docs/assets/gallery/window.png" width="400" alt="Small window with a white field in it">

### Terminal
<!-- gallery: terminal -->
```latex
\begin{terminal}{candump vcan0}
  \$ cansend vcan0 210\#01\\
  (0.000000) vcan0 210 [1] 01
\end{terminal}
```

<img src="docs/assets/gallery/terminal.png" width="400" alt="Black window with green pixel letters">

### Notepad with a listing
<!-- gallery: notepad -->
```latex
\begin{notepad}{fib.py}
\begin{lstlisting}[language=Python]
def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a  # fib(10) = 55
\end{lstlisting}
\end{notepad}
```

<img src="docs/assets/gallery/notepad.png" width="400" alt="White window with a program in Python">

### Messages
<!-- gallery: messages -->
```latex
\begin{alertblock}{Battery}
  Save the talk now.
\end{alertblock}
\begin{exampleblock}{Capybara}
  Everything is fine.
\end{exampleblock}
```

<img src="docs/assets/gallery/messages.png" width="400" alt="Two messages, one with a warning sign, one with an information sign">

### Dialog
<!-- gallery: dialog -->
```latex
\begin{dialog}[question]
    {thesis.tex}{Yes,No,Cancel}
  The file has changed. Save it?
\end{dialog}
```

<img src="docs/assets/gallery/dialog.png" width="400" alt="Question with three buttons">

### Controls
<!-- gallery: controls -->
```latex
\checked Tests \quad
\unchecked Sleep \par\medskip
\progress[50mm]{0.7} \par\medskip
\button{Send}
\button[pressed]{Hold} \par\medskip
\menupath{Start,Programs,Lamp}
```

<img src="docs/assets/gallery/controls.png" width="400" alt="Check boxes, progress bar, buttons, path in a menu">

### Chart
<!-- gallery: chart -->
```latex
\begin{tikzpicture}
  \begin{axis}[desktop95,
      width=88mm, height=48mm,
      xlabel=t, ylabel=u]
    \addplot+[domain=0:9,
      samples=90] {sin(deg(x))};
    \addplot+[domain=0:9,
      samples=90] {exp(-x/3)};
  \end{axis}
\end{tikzpicture}
```

<img src="docs/assets/gallery/chart.png" width="400" alt="Chart made with pgfplots">

### Icons
<!-- gallery: icons -->
```latex
\desktopicon[black]{robot}{robot}
\desktopicon[black]{hare}{hare}
\desktopicon[black]{moon}{night}
\pixelicon[64]{capybara}
\pixelicon[16]{lamp}
```

<img src="docs/assets/gallery/icons.png" width="400" alt="Icons in three sizes, two of them with labels">

`\windowicon{scope}` sets the icon in the title bar, `\titleicon{bcm}` the big one on the first slide. These are all 53, their names are in `\allpixelicons`:

![All 53 icons with their names](docs/assets/icons.png)

The icons are drawn as 32 by 32 pixels in [tools/style](tools/style). `tools/make_icons.py` joins equal pixels into rectangles and writes them as one fill per colour, so a slide with fifty icons still compiles quickly and stays sharp at any size.

## Colours and options

![Four schemes: teal, plum, dark, amber](docs/assets/variants.png)

| Option | Default | Effect |
|---|---|---|
| `scheme=<name>` | `teal` | table of colours: `teal`, `plum`, `dark`, `amber` |
| `dark` | off | the same as `scheme=dark` |
| `menu` | off | sections of the talk as a menu under the title bar |
| `taskbar=false` | on | no task bar, more room for the window |
| `progress=false` | on | only the number of the slide in the corner |
| `desk=<colour>` | from the scheme | colour of the desktop, any xcolor expression |
| `bar=<colour>` | from the scheme | colour of the title bars and of the accents |
| `fontpath=<folder/>` | `fonts/` | where the font files are |

A scheme can change in the middle of a talk, and you can add your own. Colours that you do not name are taken from `teal`:

```latex
\dnfusescheme{dark}
\dnfscheme{mint}{desk=20,90,70;face=200,214,206;bar=0,96,72}
\dnfusescheme{mint}
```

In all four schemes the letters have a contrast of at least 4.5 to 1 against the window, the white field and the title bar. A test calculates it from the table of colours.

## Why the edges are sharp

A button from 1995 has four lines: white and black outside, light and dark grey inside. If you draw them as TikZ lines, their ends are mitred or rounded, and a corner looks blurred on a projector. Here every edge is a filled polygon, one theme pixel (0.35 mm) wide:

```latex
\newcommand{\dnfline}[4]{% {south west}{north east}{colour top left}{colour bottom right}
  \fill[#3] let \p1=(#1),\p2=(#2) in (\x1,\y1) -- (\x1,\y2) -- (\x2,\y2)
    -- (\x2-\dnfpx,\y2-\dnfpx) -- (\x1+\dnfpx,\y2-\dnfpx) -- (\x1+\dnfpx,\y1+\dnfpx) -- cycle; ...}
```

Windows, buttons, fields and the task bar all use this one macro with different colours. That is also why a new scheme is only a table of sixteen colours.

## What went wrong and what I changed

| Before | Now |
|---|---|
| October 2026: positions typed for 160 by 90 mm, other proportions broke | every position is computed from the size of the paper, 16:9, 16:10 and 4:3 are tested |
| October 2026: labels of my group and course written into the task bar | title and author come from the talk |
| October 2026: the title of the slide needed `remember picture` and two runs | the title is drawn with the window |
| 1.0.0: a long title ran under the three buttons of the window | it gets smaller letters, down to 5/8 of their size |
| 1.0.0: red and green text on grey windows had a contrast of 3.2 and 2.8 | darker red and green, at least 4.5 |
| 1.0.0: black signs on dark buttons in the dark variant | the signs have the colour of the text |
| 1.0.0: the first button of a dialog could touch the big sign | buttons stand in the middle of the text |
| draft of 1.1.0: after a change of the scheme in the middle of a talk plain text kept its old colour, because beamer sets it only once | the scheme sets it again, a test reads the colour of single words |
| 1.0.0: the tests left out an engine that did not work and said nothing | the summary names a skipped engine, in CI a missing one is an error |

## Tests

```sh
pip install pytest pillow
python -m pytest -rs tests
```

The tests need TeX Live and poppler. They compile the template, the archive for Overleaf and a talk that changes its scheme with every engine they find, and the example talks, the manual and the gallery with XeLaTeX. They look for errors and overfull boxes, count the pages, check that the fonts are embedded and read the colours of points and words on the slides. An engine that does not work on your computer is skipped and named in the summary. CI needs all three.

## Structure

```
tex/          the theme: colours, fonts, windows, controls, icons
fonts/        Liberation Sans and Mono, VT323, with their licences
examples/     template, two example talks, script that builds the colour schemes
docs/         manual, example talks as PDF, pictures
tools/        icons, gallery, films, archive for Overleaf
tests/        tests
coursework/   the first version from October 2026
```

The first version was made for the talk about the topic of my master's thesis. The files in `coursework/` were put into git in December 2026, each commit carries the date of its file. Everything else carries the day on which it was written.

## Limits

- The fonts are loaded from a folder next to the talk. If you install the theme in a TeX tree, set `fontpath`.
- pdfLaTeX uses Helvetica and Courier in place of the fonts from the folder.
- The menu shows sections only. Subsections appear in the table of contents.
- The title of a slide has one line. There is room for about 100 characters in 16:9 and about 75 in 4:3, the buttons cut the rest.
- The task bar cuts a long title of the talk. `\title[short]{long}` gives the task bar its own text.

## Licence

Code and icons: [MIT](LICENSE). Fonts: SIL Open Font License 1.1, texts in [fonts](fonts). The look is my own drawing of a desktop from the nineties. The theme has no connection with any producer of operating systems.

Contact: mail@kropyva.com
