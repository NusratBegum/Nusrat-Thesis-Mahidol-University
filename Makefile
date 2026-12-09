# Build the thesis: make, make check, make clean
TEX = pdflatex -interaction=nonstopmode -halt-on-error
export PATH := /Library/TeX/texbin:$(PATH)

main.pdf: main.tex preamble.tex thesis.tex chapters/*.tex abstract.tex acknowledgements.tex abbreviations.tex appendix_impl.tex references.bib muthesis2026.cls figures/*
	$(TEX) main.tex >/dev/null
	bibtex main >/dev/null
	$(TEX) main.tex >/dev/null
	$(TEX) main.tex >/dev/null
	@if command -v gs >/dev/null 2>&1; then \
		gs -q -dPDFA=2 -dBATCH -dNOPAUSE -sColorConversionStrategy=RGB -sDEVICE=pdfwrite -dPDFACompatibilityPolicy=1 -sOutputFile=main.pdfa.pdf main.pdf && \
		mv main.pdfa.pdf main.pdf; \
	fi

check: main.pdf
	@n=$$(grep -c "Overfull\|undefined\|Float too large\|^!" main.log); echo "problems: $$n"; test $$n -eq 0
	@python3 tests/check_float_order.py
	@python3 -m unittest discover -s tests -q
	@pdfinfo -meta main.pdf 2>/dev/null | grep -q pdfaid:part || echo "note: main.pdf is not PDF/A (needed only for the e-Thesis upload)"

clean:
	rm -f *.aux *.log *.out *.toc *.lof *.lot *.bbl *.blg *.synctex.gz chapters/*.aux

.PHONY: check clean
