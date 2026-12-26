**English** | [Polski](README.pl.md)

![desktop95: LaTeX source on the left, finished slides on the right](docs/assets/banner.gif)

[![CI](https://github.com/hapole0n/beamer-theme-desktop95/actions/workflows/ci.yml/badge.svg)](https://github.com/hapole0n/beamer-theme-desktop95/actions/workflows/ci.yml)
[![Licence: MIT](https://img.shields.io/badge/licence-MIT-000080)](LICENSE)
[![LaTeX: beamer](https://img.shields.io/badge/LaTeX-beamer-008080)](https://ctan.org/pkg/beamer)

# desktop95

A beamer theme that looks like a computer desktop from the middle of the nineties. Every slide is a window with a title bar, the task bar at the bottom shows how far you are, blocks are small windows and alerts are dialogs with a sign. I made the first version in October 2026 for the talk about the topic of my master's thesis. This one is written again, with options, icons and tests.

![The example talk, slide by slide](docs/assets/talk.gif)

## Start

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

Copy `tex/` and `fonts/` next to your file and compile:

```sh
TEXINPUTS=.:tex//: xelatex talk.tex
```

The theme is tested with XeLaTeX, LuaLaTeX and pdfLaTeX. pdfLaTeX uses Helvetica and Courier in place of the fonts from the folder. Everything is described in the [manual](docs/manual.pdf), which is a talk made with the theme. [examples/demo.tex](examples/demo.tex) uses all the parts, [examples/template.tex](examples/template.tex) is the shortest file to start from.

## Options

| Option | Default | Effect |
|---|---|---|
| `menu` | off | sections of the talk as a menu under the title bar |
| `taskbar=false` | on | no task bar, more room for the window |
| `progress=false` | on | only the number of the slide in the corner |
| `dark` | off | dark windows |
| `desk=<colour>` | teal | colour of the desktop, any xcolor expression |
| `bar=<colour>` | navy | colour of the title bars and of the accents |
| `fontpath=<folder/>` | `fonts/` | where the font files are |

![Four variants: default, dark, plum](docs/assets/variants.png)

## Windows, dialogs, controls

| Write | Get |
|---|---|
| `\begin{window}{title}` | small window |
| `\begin{field}` | white sunken field for a table |
| `\begin{terminal}{title}` | black window with green pixel letters |
| `\begin{notepad}{file.txt}` | white window for a listing |
| `\begin{alertblock}{title}`, `\begin{exampleblock}{title}` | message with a warning or an information sign |
| `\begin{dialog}[question]{title}{Yes,No}` | message with buttons |
| `\button{OK}`, `\checked`, `\unchecked`, `\progress{0.7}` | controls |
| `\begin{axis}[desktop95]` | pgfplots chart in the colours of the theme |
| `\windowicon{scope}`, `\titleicon{bcm}` | icon in the title bar, icon on the first slide |
| `\pixelicon[32]{robot}`, `\desktopicon{robot}{label}` | an icon anywhere |

![All 47 icons with their names](docs/assets/icons.png)

I drew the icons as 32 by 32 pixels in [tools/style](tools/style). `tools/make_icons.py` joins equal pixels into rectangles and writes them as one fill per colour, so a slide with forty icons still compiles quickly and stays sharp at any size.

## Why the edges are sharp

A button from 1995 has four lines: white and black outside, light and dark grey inside. If you draw them as TikZ lines, their ends are mitred or rounded, and a corner looks blurred on a projector. Here every edge is a filled polygon, one theme pixel (0.35 mm) wide:

```latex
\newcommand{\dnfline}[4]{% {south west}{north east}{colour top left}{colour bottom right}
  \fill[#3] let \p1=(#1),\p2=(#2) in (\x1,\y1) -- (\x1,\y2) -- (\x2,\y2)
    -- (\x2-\dnfpx,\y2-\dnfpx) -- (\x1+\dnfpx,\y2-\dnfpx) -- (\x1+\dnfpx,\y1+\dnfpx) -- cycle; ...}
```

Windows, buttons, fields and the task bar all use this one macro with different colours. That is also why the dark variant needed only a new table of colours.

## What went wrong and what I changed

| First version, October 2026 | Now |
|---|---|
| positions typed for 160 by 90 mm, other proportions broke | every position is computed from the size of the paper, 16:9 and 4:3 are tested |
| labels of my group and course written into the task bar | title and author come from the talk |
| title of the slide needed `remember picture` and two runs | title is drawn with the window |
| icons in one colour, 12 by 12 pixels | 47 icons in colour, 32 by 32 and 16 by 16 |
| only XeLaTeX | three engines |

## Tests

```sh
pip install pytest pillow
python -m pytest tests
```

The tests compile the template with every engine they find, the example talk and the manual. They look for errors and overfull boxes, count the pages, check that the fonts are embedded and read the colours of single points on the slides.

## Structure

```
tex/          the theme: colours, fonts, windows, controls, icons
fonts/        Liberation Sans and Mono, VT323, with their licences
examples/     template, example talk, script that builds the colour variants
docs/         manual and pictures
tools/        drawing of the icons and of the pictures on this page
tests/        tests
coursework/   the first version from October 2026
```

## Limits

- The fonts are loaded from a folder next to the talk. If you install the theme in a TeX tree, set `fontpath`.
- The menu shows sections only. Subsections appear in the table of contents.
- A long title of a slide is cut by the buttons of the window, there is no second line.

## Licence

Code and icons: [MIT](LICENSE). Fonts: SIL Open Font License 1.1, texts in [fonts](fonts). The look is my own drawing of a desktop from the nineties. The theme has no connection with any producer of operating systems.

Contact: mail@kropyva.com
