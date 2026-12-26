[English](README.md) | **Polski**

![desktop95: po lewej źródło w LaTeX-u, po prawej gotowe slajdy](docs/assets/banner.gif)

[![CI](https://github.com/hapole0n/beamer-theme-desktop95/actions/workflows/ci.yml/badge.svg)](https://github.com/hapole0n/beamer-theme-desktop95/actions/workflows/ci.yml)
[![Licencja: MIT](https://img.shields.io/badge/licencja-MIT-000080)](LICENSE)
[![LaTeX: beamer](https://img.shields.io/badge/LaTeX-beamer-008080)](https://ctan.org/pkg/beamer)

# desktop95

Motyw do beamera, w którym prezentacja wygląda jak pulpit komputera z połowy lat dziewięćdziesiątych. Każdy slajd jest oknem z paskiem tytułu, pasek zadań na dole pokazuje postęp, bloki są małymi oknami, a ostrzeżenia oknami dialogowymi ze znakiem. Pierwszą wersję zrobiłem w październiku 2026 na prezentację tematu pracy magisterskiej. Tę napisałem od nowa: ma opcje, ikony i testy.

![Przykładowa prezentacja, slajd po slajdzie](docs/assets/talk.gif)

## Początek

```latex
\documentclass[aspectratio=169]{beamer}
\usetheme[menu]{desktop95}
\title{Moja prezentacja}
\author{Ja}
\begin{document}
\begin{frame}{Instalator}\titlepage\end{frame}
\begin{frame}{Pierwsze okno} Tekst \end{frame}
\shutdown{Teraz można bezpiecznie zadawać pytania.}
\end{document}
```

Skopiuj foldery `tex/` i `fonts/` obok swojego pliku i skompiluj:

```sh
TEXINPUTS=.:tex//: xelatex prezentacja.tex
```

Motyw sprawdzam w XeLaTeX-u, LuaLaTeX-u i pdfLaTeX-u. W pdfLaTeX-u zamiast czcionek z folderu są Helvetica i Courier. Całość opisuje [instrukcja](docs/manual.pdf), która sama jest prezentacją w tym motywie. Plik [examples/demo.tex](examples/demo.tex) używa wszystkich elementów, a [examples/template.tex](examples/template.tex) jest najkrótszym plikiem na start.

## Opcje

| Opcja | Domyślnie | Działanie |
|---|---|---|
| `menu` | wyłączone | sekcje prezentacji jako menu pod paskiem tytułu |
| `taskbar=false` | włączony | bez paska zadań, okno jest większe |
| `progress=false` | włączony | w rogu zostaje sam numer slajdu |
| `dark` | wyłączone | ciemne okna |
| `desk=<kolor>` | morski | kolor pulpitu, dowolne wyrażenie xcolor |
| `bar=<kolor>` | granatowy | kolor pasków tytułu i wyróżnień |
| `fontpath=<folder/>` | `fonts/` | miejsce z plikami czcionek |

![Cztery warianty: domyślny, ciemny, śliwkowy](docs/assets/variants.png)

## Okna, komunikaty, przyciski

| Wpisujesz | Dostajesz |
|---|---|
| `\begin{window}{tytuł}` | małe okno |
| `\begin{field}` | białe pole na tabelę |
| `\begin{terminal}{tytuł}` | czarne okno z zielonymi literami |
| `\begin{notepad}{plik.txt}` | białe okno na kod |
| `\begin{alertblock}{tytuł}`, `\begin{exampleblock}{tytuł}` | komunikat ze znakiem ostrzeżenia albo informacji |
| `\begin{dialog}[question]{tytuł}{Tak,Nie}` | komunikat z przyciskami |
| `\button{OK}`, `\checked`, `\unchecked`, `\progress{0.7}` | przyciski, pola wyboru, pasek postępu |
| `\begin{axis}[desktop95]` | wykres pgfplots w kolorach motywu |
| `\windowicon{scope}`, `\titleicon{bcm}` | ikona na pasku tytułu, ikona na pierwszym slajdzie |
| `\pixelicon[32]{robot}`, `\desktopicon{robot}{podpis}` | ikona w dowolnym miejscu |

![Wszystkie 47 ikon z nazwami](docs/assets/icons.png)

Ikony narysowałem w siatce 32 na 32 piksele, są w [tools/style](tools/style). Skrypt `tools/make_icons.py` łączy jednakowe piksele w prostokąty i zapisuje je jako jedno wypełnienie na kolor. Dzięki temu slajd z czterdziestoma ikonami kompiluje się szybko i jest ostry w każdym powiększeniu.

## Dlaczego krawędzie są ostre

Przycisk z 1995 roku ma cztery linie: na zewnątrz białą i czarną, w środku jasnoszarą i ciemnoszarą. Gdy narysuje się je zwykłymi liniami TikZ, ich końce są ścięte albo zaokrąglone i na rzutniku narożnik wygląda na rozmyty. Tutaj każda krawędź jest wypełnionym wielokątem o szerokości jednego piksela motywu (0,35 mm):

```latex
\newcommand{\dnfline}[4]{% {lewy dolny}{prawy górny}{kolor górny lewy}{kolor dolny prawy}
  \fill[#3] let \p1=(#1),\p2=(#2) in (\x1,\y1) -- (\x1,\y2) -- (\x2,\y2)
    -- (\x2-\dnfpx,\y2-\dnfpx) -- (\x1+\dnfpx,\y2-\dnfpx) -- (\x1+\dnfpx,\y1+\dnfpx) -- cycle; ...}
```

Okna, przyciski, pola i pasek zadań korzystają z tego jednego makra, zmieniają się tylko kolory. Dlatego do wariantu ciemnego wystarczyła nowa tabela kolorów.

## Co nie działało i co zmieniłem

| Pierwsza wersja, październik 2026 | Teraz |
|---|---|
| położenia wpisane dla 160 na 90 mm, inne proporcje się rozjeżdżały | wszystko liczy się z rozmiaru strony, testy sprawdzają 16:9 i 4:3 |
| nazwa mojej grupy i przedmiotu wpisana w pasek zadań | tytuł i autor pochodzą z prezentacji |
| tytuł slajdu wymagał `remember picture` i dwóch przebiegów | tytuł rysuje się razem z oknem |
| ikony jednokolorowe, 12 na 12 pikseli | 47 kolorowych ikon, 32 na 32 i 16 na 16 |
| tylko XeLaTeX | trzy silniki |

## Testy

```sh
pip install pytest pillow
python -m pytest tests
```

Testy kompilują szablon w każdym silniku, jaki znajdą, a do tego przykładową prezentację i instrukcję. Szukają błędów i wystających ramek, liczą strony, sprawdzają osadzenie czcionek i odczytują kolory wybranych punktów na slajdach.

## Pliki

```
tex/          motyw: kolory, czcionki, okna, przyciski, ikony
fonts/        Liberation Sans i Mono, VT323, razem z licencjami
examples/     szablon, przykładowa prezentacja, skrypt z wariantami kolorów
docs/         instrukcja i obrazki
tools/        rysowanie ikon i obrazków z tej strony
tests/        testy
coursework/   pierwsza wersja z października 2026
```

## Ograniczenia

- Czcionki wczytują się z folderu obok prezentacji. Po instalacji w drzewie TeX trzeba ustawić `fontpath`.
- Menu pokazuje tylko sekcje. Podsekcje są w spisie treści.
- Długi tytuł slajdu ucinają przyciski okna, drugiej linii nie ma.

## Licencja

Kod i ikony: [MIT](LICENSE). Czcionki: SIL Open Font License 1.1, teksty licencji są w [fonts](fonts). Wygląd to mój własny rysunek pulpitu z lat dziewięćdziesiątych. Motyw nie jest związany z żadnym producentem systemów operacyjnych.

Kontakt: mail@kropyva.com
