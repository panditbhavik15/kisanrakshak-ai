# Paper P6

Compile with:

    cd manuscripts/P6
    latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex

Render diagrams:

    python manuscripts/P6/figures/render_figures.py

The LLM interface is specified but not executed. All quantitative outputs
are illustrative and synthetic. LaTeX is verified through the GitHub
Actions latex-compile job because no local LaTeX toolchain is available.