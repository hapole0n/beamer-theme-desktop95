[English](README.md) | **Polski**

![Po lewej powstaje plik w LaTeX-u, po prawej pojawiają się zrobione z niego slajdy](docs/assets/banner.webp)

[![CI](https://github.com/hapole0n/beamer-theme-desktop95/actions/workflows/ci.yml/badge.svg)](https://github.com/hapole0n/beamer-theme-desktop95/actions/workflows/ci.yml)
[![Licencja: MIT](https://img.shields.io/badge/licencja-MIT-000080)](LICENSE)
[![LaTeX: beamer](https://img.shields.io/badge/LaTeX-beamer-008080)](https://ctan.org/pkg/beamer)

# desktop95

Motyw do beamera, w którym prezentacja wygląda jak pulpit komputera z połowy lat dziewięćdziesiątych. Każdy slajd jest oknem z paskiem tytułu, pasek zadań na dole pokazuje postęp, bloki są małymi oknami, a ostrzeżenia komunikatami ze znakiem. Ma cztery zestawy kolorów i 53 ikony z pikseli. Po każdym pushu CI kompiluje go w XeLaTeX-u, LuaLaTeX-u i pdfLaTeX-u.

Na filmie powstaje plik [examples/cebularz.tex](examples/cebularz.tex) ([PDF](docs/cebularz.pdf)), krótka prezentacja o cebularzu. Każdy slajd po prawej to strona, którą XeLaTeX zrobił z tekstu wpisanego do tej chwili.

## Uruchomienie w trzech wierszach

```sh
git clone https://github.com/hapole0n/beamer-theme-desktop95
cd beamer-theme-desktop95
TEXINPUTS=.:tex//: xelatex examples/cebularz.tex
```

Ostatni wiersz trzeba uruchomić dwa razy, wtedy zgadza się menu i liczba slajdów. Do własnej prezentacji skopiuj `tex/` i `fonts/` obok swojego pliku. Zacznij od poniższego kodu i skompiluj go tym samym poleceniem:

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

**Overleaf:** `python tools/make_zip.py` zapisuje `build/desktop95-overleaf.zip`. Prześlij go jako nowy projekt i wybierz kompilator XeLaTeX. Pliki stylu leżą obok `main.tex`, więc nie trzeba ustawiać ścieżek. Testy rozpakowują to archiwum do pustego folderu i kompilują je tam w każdym silniku, jaki znajdą. Na samym Overleafie jeszcze tego nie sprawdziłem.

## Dłuższa prezentacja

![Przykładowa prezentacja o magistrali CAN, slajd po slajdzie](docs/assets/talk.webp)

Plik [examples/demo.tex](examples/demo.tex) ([PDF](docs/demo.pdf)) używa wszystkich elementów motywu. [Instrukcja](docs/manual.pdf) też jest prezentacją w tym motywie.

## Galeria

Każdy obrazek powstaje z kodu, który stoi nad nim: [tools/make_gallery.py](tools/make_gallery.py) czyta bloki z tej strony i je kompiluje.

### Okno i pole
<!-- gallery: window -->
```latex
\begin{window}{Any title}
  Text or a picture.
  \begin{field}
    A white field for a table.
  \end{field}
\end{window}
```

<img src="docs/assets/gallery/window.png" width="400" alt="Małe okno z białym polem">

### Terminal
<!-- gallery: terminal -->
```latex
\begin{terminal}{candump vcan0}
  \$ cansend vcan0 210\#01\\
  (0.000000) vcan0 210 [1] 01
\end{terminal}
```

<img src="docs/assets/gallery/terminal.png" width="400" alt="Czarne okno z zielonymi literami z pikseli">

### Notatnik z kodem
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

<img src="docs/assets/gallery/notepad.png" width="400" alt="Białe okno z programem w Pythonie">

### Komunikaty
<!-- gallery: messages -->
```latex
\begin{alertblock}{Battery}
  Save the talk now.
\end{alertblock}
\begin{exampleblock}{Capybara}
  Everything is fine.
\end{exampleblock}
```

<img src="docs/assets/gallery/messages.png" width="400" alt="Dwa komunikaty, jeden ze znakiem ostrzeżenia, drugi ze znakiem informacji">

### Pytanie
<!-- gallery: dialog -->
```latex
\begin{dialog}[question]
    {thesis.tex}{Yes,No,Cancel}
  The file has changed. Save it?
\end{dialog}
```

<img src="docs/assets/gallery/dialog.png" width="400" alt="Pytanie z trzema przyciskami">

### Przyciski i pola wyboru
<!-- gallery: controls -->
```latex
\checked Tests \quad
\unchecked Sleep \par\medskip
\progress[50mm]{0.7} \par\medskip
\button{Send}
\button[pressed]{Hold} \par\medskip
\menupath{Start,Programs,Lamp}
```

<img src="docs/assets/gallery/controls.png" width="400" alt="Pola wyboru, pasek postępu, przyciski, ścieżka w menu">

### Wykres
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

<img src="docs/assets/gallery/chart.png" width="400" alt="Wykres z pgfplots">

### Ikony
<!-- gallery: icons -->
```latex
\desktopicon[black]{robot}{robot}
\desktopicon[black]{hare}{hare}
\desktopicon[black]{moon}{night}
\pixelicon[64]{capybara}
\pixelicon[16]{lamp}
```

<img src="docs/assets/gallery/icons.png" width="400" alt="Ikony w trzech rozmiarach">

`\windowicon{scope}` ustawia ikonę na pasku tytułu, a `\titleicon{bcm}` dużą ikonę na pierwszym slajdzie. Oto wszystkie 53, ich nazwy są w `\allpixelicons`:

![Wszystkie 53 ikony z nazwami](docs/assets/icons.png)

Ikony są narysowane w siatce 32 na 32 piksele, a ich źródła są w folderze [tools/style](tools/style). Skrypt `tools/make_icons.py` łączy jednakowe piksele w prostokąty i zapisuje je jako jedno wypełnienie na kolor. Dzięki temu slajd z pięćdziesięcioma ikonami kompiluje się szybko i jest ostry w każdym powiększeniu.

## Kolory i opcje

![Cztery zestawy kolorów: teal, plum, dark, amber](docs/assets/variants.png)

| Opcja | Domyślnie | Działanie |
|---|---|---|
| `scheme=<nazwa>` | `teal` | zestaw kolorów: `teal`, `plum`, `dark`, `amber` |
| `dark` | wyłączone | to samo co `scheme=dark` |
| `menu` | wyłączone | sekcje prezentacji jako menu pod paskiem tytułu |
| `taskbar=false` | włączony | bez paska zadań, okno jest większe |
| `progress=false` | włączony | w rogu zostaje sam numer slajdu |
| `desk=<kolor>` | z zestawu | kolor pulpitu, dowolne wyrażenie xcolor |
| `bar=<kolor>` | z zestawu | kolor pasków tytułu i wyróżnień |
| `fontpath=<folder/>` | `fonts/` | miejsce z plikami czcionek |

Zestaw można zmienić w środku prezentacji, można też dodać własny. Kolory, których nie wymienisz, są z zestawu `teal`:

```latex
\dnfusescheme{dark}
\dnfscheme{mint}{desk=20,90,70;face=200,214,206;bar=0,96,72}
\dnfusescheme{mint}
```

We wszystkich czterech zestawach kontrast liter wobec okna, białego pola i paska tytułu wynosi co najmniej 4,5 do 1. Liczy to test na podstawie tabeli kolorów.

## Dlaczego krawędzie są ostre

Przycisk z 1995 roku ma cztery linie: na zewnątrz białą i czarną, w środku jasnoszarą i ciemnoszarą. Gdy narysuje się je zwykłymi liniami TikZ, ich końce są ścięte albo zaokrąglone i na rzutniku narożnik wygląda na rozmyty. Tutaj każda krawędź jest wypełnionym wielokątem o szerokości jednego piksela motywu (0,35 mm):

```latex
\newcommand{\dnfline}[4]{% {lewy dolny}{prawy górny}{kolor górny lewy}{kolor dolny prawy}
  \fill[#3] let \p1=(#1),\p2=(#2) in (\x1,\y1) -- (\x1,\y2) -- (\x2,\y2)
    -- (\x2-\dnfpx,\y2-\dnfpx) -- (\x1+\dnfpx,\y2-\dnfpx) -- (\x1+\dnfpx,\y1+\dnfpx) -- cycle; ...}
```

Okna, przyciski, pola i pasek zadań korzystają z tego jednego makra, zmieniają się tylko kolory. Dlatego nowy zestaw to tylko tabela szesnastu kolorów.

## Co nie działało i co zmieniłem

| Wcześniej | Teraz |
|---|---|
| październik 2026: położenia wpisane dla 160 na 90 mm, inne proporcje się rozjeżdżały | wszystko liczy się z rozmiaru strony, testy sprawdzają 16:9, 16:10 i 4:3 |
| październik 2026: nazwa mojej grupy i przedmiotu wpisana w pasek zadań | tytuł i autor pochodzą z prezentacji |
| październik 2026: tytuł slajdu wymagał `remember picture` i dwóch przebiegów | tytuł rysuje się razem z oknem |
| 1.0.0: długi tytuł wchodził pod trzy przyciski okna | litery się zmniejszają, najwyżej do 5/8 wielkości |
| 1.0.0: czerwony i zielony tekst na szarym oknie miał kontrast 3,2 i 2,8 | ciemniejsza czerwień i zieleń, co najmniej 4,5 |
| 1.0.0: czarne znaki na ciemnych przyciskach w wariancie ciemnym | znaki mają kolor tekstu |
| 1.0.0: pierwszy przycisk komunikatu mógł dotykać dużego znaku | przyciski stoją pośrodku tekstu |
| szkic 1.1.0: po zmianie zestawu w środku prezentacji zwykły tekst miał stary kolor, bo beamer ustawia go tylko raz | zestaw ustawia go ponownie, a test odczytuje kolor pojedynczych słów |
| 1.0.0: testy pomijały silnik, który nie działał, i nic o tym nie mówiły | podsumowanie wymienia pominięty silnik, a w CI jego brak jest błędem |

## Testy

```sh
pip install pytest pillow
python -m pytest -rs tests
```

Do testów potrzebne są TeX Live i poppler. Szablon, archiwum dla Overleafa i prezentacja, która zmienia zestaw kolorów, kompilują się w każdym silniku, jaki testy znajdą, a przykładowe prezentacje, instrukcja i galeria w XeLaTeX-u. Testy szukają błędów i wystających ramek, liczą strony, sprawdzają osadzenie czcionek i odczytują kolory punktów i słów na slajdach. Silnik, który nie działa na danym komputerze, jest pomijany i wymieniony w podsumowaniu. CI wymaga wszystkich trzech.

## Pliki

```
tex/          motyw: kolory, czcionki, okna, przyciski, ikony
fonts/        Liberation Sans i Mono, VT323, razem z licencjami
examples/     szablon, dwie przykładowe prezentacje, skrypt z zestawami kolorów
docs/         instrukcja, przykładowe prezentacje w PDF, obrazki
tools/        ikony, galeria, filmy, archiwum dla Overleafa
tests/        testy
coursework/   pierwsza wersja z października 2026
```

Pierwsza wersja powstała na prezentację tematu pracy magisterskiej. Pliki z `coursework/` trafiły do gita w grudniu 2026, a każdy commit ma datę swojego pliku. Cała reszta ma datę dnia, w którym powstała.

## Ograniczenia

- Czcionki wczytują się z folderu obok prezentacji. Po instalacji w drzewie TeX trzeba ustawić `fontpath`.
- W pdfLaTeX-u zamiast czcionek z folderu są Helvetica i Courier.
- Menu pokazuje tylko sekcje. Podsekcje są w spisie treści.
- Tytuł slajdu ma jeden wiersz. Mieści się w nim około 100 znaków w 16:9 i około 75 w 4:3, resztę ucinają przyciski okna.
- Pasek zadań ucina długi tytuł prezentacji. `\title[krótki]{długi}` daje mu osobny tekst.

## Licencja

Kod i ikony: [MIT](LICENSE). Czcionki: SIL Open Font License 1.1, teksty licencji są w [fonts](fonts). Wygląd to mój własny rysunek pulpitu z lat dziewięćdziesiątych. Motyw nie jest związany z żadnym producentem systemów operacyjnych.

Kontakt: mail@kropyva.com
