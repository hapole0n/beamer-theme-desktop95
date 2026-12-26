#!/bin/sh
# The example talk in other colours and proportions, one PDF for each variant, in build/.
set -e
cd "$(dirname "$0")/.."
mkdir -p build
export TEXINPUTS=".:$PWD/tex//:"
build() { # name, options of the theme, options of beamer
  sed -e "s/\[aspectratio=169,11pt\]/[$3]/" examples/demo.tex > "build/$1.tex"
  for pass in 1 2; do xelatex -interaction=nonstopmode -halt-on-error -output-directory=build "\\def\\themeoptions{$2}\\input{build/$1.tex}" >/dev/null; done
  echo "build/$1.pdf"
}
build teal "menu" "aspectratio=169,11pt"
build plum "menu,scheme=plum" "aspectratio=169,11pt"
build dark "menu,scheme=dark" "aspectratio=169,11pt"
build amber "menu,scheme=amber" "aspectratio=169,11pt"
build classic "menu,progress=false" "aspectratio=43,11pt"
