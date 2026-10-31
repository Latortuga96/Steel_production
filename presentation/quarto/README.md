# Quarto slides

Scientific presentation of the project in English: 29 slides, 16:9 (1600 × 900).
The story runs Introduction → Method → Data → Results → Discussion → Conclusion → Future work.
Every number on a slide carries a tag that says how we know it: **Measured**, **Inferred** or **Assumed**.

| File | Contents |
|---|---|
| `slides.qmd` | Slides and speaker notes (press `S` in the browser) |
| `styles.css` | Theme: colours, type and layout classes |
| `figures/*.svg` | Charts and site schematic |
| `scripts/make_figures.py` | Rebuilds the figures from `outputs/` and `metadata/` |
| `slides-preview.pdf` | Preview export of the rendered deck |

## Render

Use Quarto 1.4 or later.

```sh
python presentation/quarto/scripts/make_figures.py   # optional: needs matplotlib
quarto render presentation/quarto/slides.qmd         # writes slides.html
quarto preview presentation/quarto/slides.qmd        # live preview
```

To export a PDF, open `slides.html?print-pdf` in Chrome and print to PDF.
Fonts (Inter, Source Serif 4, JetBrains Mono) load from Google Fonts, so render and present with a network connection,
or install the fonts locally.

Fill in the placeholders on the title slide: `[Presenter name]`, `[Affiliation]`, `[Event]`, `[Date]`.
