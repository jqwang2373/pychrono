# IEEE Access Clean Submission Package

Main source:

- `access.tex`

Build command:

```bash
latexmk -pdf access.tex
```

Expected output:

- `access.pdf`

Included source assets:

- IEEE Access class/style/font files required by `ieeeaccess.cls`
- `references.bib`, `access.bbl`, and `IEEEtran.bst`
- Figures referenced by `access.tex`
- Tables included by `access.tex`
- Appendix listings referenced by `access.tex`
- Author biography photos

Excluded from this clean package:

- LaTeX build intermediates such as `.aux`, `.log`, `.fls`, `.fdb_latexmk`, `.out`, `.blg`
- Layout-review screenshots such as `access_layout_*`, `access_after_*`, and `access_page*_review`
