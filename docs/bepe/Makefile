all: bib tex
	pdflatex proposta.tex
	evince proposta.pdf &

bib: proposta.bib
	pdflatex proposta.tex
	bibtex proposta

tex: proposta.tex
	pdflatex proposta.tex

clean:
	rm *.bbl *.aux *.blg *.log *.pdf
