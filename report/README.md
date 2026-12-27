# Report (LaTeX)

Compile from this folder:

```bash
latexmk -pdf main.tex
```

- `main.tex`: preamble, title, section order
- `sections/`: one file per section
- `references.bib`: bibliography (biblatex + biber)
- Figures are read directly from `../data_analysis/figures/` and
  `../new_merit_order/figures/`, so re-running the model updates the report.

Yellow "To write" boxes mark sections still to be written. On Overleaf, upload
the whole repository (or the `report/` folder plus the figure folders) and set
`report/main.tex` as the main document.
