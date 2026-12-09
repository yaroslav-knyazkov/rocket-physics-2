# Builds dev/docs/latex-v2/main.pdf. latexmk drives pdflatex to a fixed point; the nomenclature
# list (\printnomenclature in main.tex) needs one extra makeindex pass beyond what pdflatex alone
# triggers -- .latexmkrc teaches latexmk that custom dependency, so a plain
# `latexmk -pdf main.tex` already runs makeindex at the right point.

MAIN := main
TEX_SOURCES := $(wildcard sections/*.tex)

.PHONY: all pdf clean

all: pdf

pdf: $(MAIN).pdf

$(MAIN).pdf: $(MAIN).tex $(TEX_SOURCES)
	latexmk -pdf $(MAIN).tex

clean:
	latexmk -C $(MAIN).tex
