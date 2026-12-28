# Weeping Katsura: guide

[Read the illustrated guide (PDF)](weepingkatsura.pdf) · [LaTeX source](weepingkatsura.tex) · [Figures](figures/)

It covers opening and rendering the model, how the tree was built, the sources used, and which parts are measured, estimated or invented.

To rebuild the figures and the PDF from the repository root (needs numpy, scipy, pillow, Graphviz and LaTeX):

```sh
python docs/make_figures.py
cd docs && latexmk -pdf weepingkatsura.tex
```

`make_figures.py` uses whatever is in `renders/`, so new renders flow into the guide the next time it is built.
