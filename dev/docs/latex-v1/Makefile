# Builds dev/docs/latex/main.pdf (§7, RP-007; the tree moved here from top-level docs/ by user
# decision 2026-12-01, mirroring v1's own dev/docs/latex/ layout -- every path in this file is
# relative to the Makefile's own directory, so the move required no change here).
# latexmk drives pdflatex to a fixed point; the nomenclature
# list (\printnomenclature in main.tex) needs one extra makeindex pass beyond what pdflatex alone
# triggers -- .latexmkrc (copied from v1, read-only reference at
# D:/Projects - Ongoing/rocket-physics/dev/docs/latex-v2/.latexmkrc) teaches latexmk that custom
# dependency, so a plain `latexmk -pdf main.tex` already runs makeindex at the right point.

MAIN := main
TEX_SOURCES := $(wildcard models/*.tex numerical/*.tex systems/*.tex analysis/*.tex appendix/*.tex)

.PHONY: all pdf clean

all: pdf

pdf: $(MAIN).pdf

$(MAIN).pdf: $(MAIN).tex preamble.tex $(TEX_SOURCES)
	latexmk -pdf $(MAIN).tex

clean:
	latexmk -C $(MAIN).tex
