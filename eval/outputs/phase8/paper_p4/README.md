# Paper P4 outputs

## Captures
See _captures/01..13 *.txt.

## Rendered pages
pages/ — pdftoppm is not available in this environment, so page PNGs were not rendered. The compiled PDF is at main.pdf (27 pages).

## Compiled PDF
main.pdf — 27 pages, 434908 bytes (from CI artifact).

## How to screenshot
After obtaining main.pdf, run:
pdftoppm -png -r 150 -f N -l N main.pdf pages/page_NN.png
