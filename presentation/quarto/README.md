# Quarto slides

Scientific presentation of the project in English: 41 slides, structured to answer the four questions of the technical-test brief, 16:9 (1600 × 900).
The story runs Introduction → Method → Data → Results → Discussion → Conclusion → Future work.
Every number on a slide carries a tag that says how we know it: **Measured**, **Inferred** or **Assumed**.

| File | Contents |
|---|---|
| `slides.qmd` | Slides and speaker notes (press `S` in the browser) |
| `styles.css` | Theme: colours, type and layout classes |
| `figures/` | Charts (SVG), maps and Sentinel-2 image chips (JPG/PNG) |
| `scripts/make_figures.py` | Rebuilds the charts from `outputs/`, `metadata/` and `data/` |
| `scripts/fetch_public_s2.py` | Downloads site crops of the 73 Sentinel-2 L2A dates from the public AWS archive |
| `scripts/make_maps.py` | Builds the study-area maps and image chips from those crops |
| `data/acquisitions.csv` | The 73 acquisition dates with scene cloud cover |
| `data/public_rerun_*.{csv,json}` | Scene-level features, states and change results from the pipeline rerun on public data |
| `slides-preview.pdf` | Preview export of the rendered deck |

## Public-data rerun

The supplied images are not in the repository. To show real maps and scene-level results, the inputs were rebuilt
from the public Sentinel-2 L2A archive (Element 84 COGs on AWS, tile 31TFJ) and the unchanged pipeline was rerun:

```sh
python presentation/quarto/scripts/fetch_public_s2.py --out /tmp/s2/data
python -m qairbon_steel.cli run --config config.example.yaml --data /tmp/s2/data --output /tmp/s2/run
python presentation/quarto/scripts/make_maps.py --data /tmp/s2/data
```

The rerun finds the same BF1 split (5 September 2023, between the 4 and 6 September views) and the same central
H2 scenario (1.16 Mt). The cloud mask comes from the L2A scene classification, so 50 rather than 57 dates pass QA.
The `run` command ends with an error if pytest is not installed (it records package versions); all result tables are
written before that step.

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
