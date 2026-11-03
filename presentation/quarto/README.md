# Quarto slides

Scientific presentation in English: a 19-slide main talk, 19 appendix slides and an appendix divider, structured around the four questions of the technical-test brief, 16:9 (1600 × 900).
The main talk covers the client brief, site, method, conditional results, monitoring and transfer. Full diagnostics, the retrospective plausibility check and future work are in the appendix.
Every number on a slide carries a tag that says how we know it: **Measured**, **Inferred** or **Assumed**.

| File | Contents |
|---|---|
| `slides.qmd` | Slides and speaker notes (press `S` in the browser) |
| `notes_presentateur.md` | French presenter notes for all 39 PDF pages, timings and cautions |
| `questions_jury.md` | 27 likely questions, suggested answers and appendix references |
| `styles.css` | Theme: colours, type and layout classes |
| `figures/` | Charts (SVG), maps and Sentinel-2 image chips (JPG/PNG) |
| `scripts/make_figures.py` | Rebuilds the charts from `outputs/`, `metadata/` and `data/` |
| `scripts/fetch_public_s2.py` | Downloads site crops of the 73 Sentinel-2 L2A dates from the public AWS archive |
| `scripts/make_maps.py` | Builds the study-area maps and image chips from those crops |
| `data/acquisitions.csv` | The 73 acquisition dates with scene cloud cover |
| `data/public_rerun_*.{csv,json}` | Scene-level features, states and change results from the pipeline rerun on public data |
| `data/annual_constrained.json`, `scripts/annual_constrained.py` | Optional band: common load fitted to the reported 2.4 Mt (1.07–1.37 Mt Jul–Dec) |
| `backtest/` | Pre-registered backtest on the Dec 2022 / Apr 2023 BF2 events: plan, configs and results |
| `scripts/backtest_summary.py`, `data/backtest_*` | Applies the pre-registered criteria and draws the backtest figure |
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

## Backtest (pre-registered)

```sh
python presentation/quarto/scripts/fetch_public_s2.py --start 2022-10 --end 2023-06 --out /tmp/s2/data_bt
python -m qairbon_steel.cli run --config presentation/quarto/backtest/config_w1.yaml --data /tmp/s2/data_bt --output /tmp/s2/bt_w1
python -m qairbon_steel.cli run --config presentation/quarto/backtest/config_w2.yaml --data /tmp/s2/data_bt --output /tmp/s2/bt_w2
python presentation/quarto/scripts/backtest_summary.py --w1 /tmp/s2/bt_w1 --w2 /tmp/s2/bt_w2
```

The `run` command stops at the production step (written for July–December 2023) after saving the
change-detection outputs, which are all the backtest uses. Results: `backtest/RESULTS.md`.

## Render

Use Quarto 1.4 or later.

```sh
python presentation/quarto/scripts/annual_constrained.py
python presentation/quarto/scripts/make_main_activity.py  # main-talk activity figure
python presentation/quarto/scripts/make_figures.py   # optional: needs matplotlib
quarto render presentation/quarto/slides.qmd         # writes slides.html
quarto preview presentation/quarto/slides.qmd        # live preview
```

To export a PDF, open `slides.html?print-pdf` in Chrome and print to PDF.
Fonts (Inter, Source Serif 4, JetBrains Mono) load from Google Fonts, so render and present with a network connection,
or install the fonts locally.

The cover names the site and study period, with the presenter below. It does not display an event date.
Its background is a real B12/B11/B8A composite of the supplied 8 July 2023 acquisition, rendered by `python presentation/quarto/scripts/make_cover_image.py --data data`. The PNG is a display asset with a fixed stretch on a 20 m UTM31N grid, not a temperature product. The source and processing are recorded in the first slide's notes.

## Correction and evidence scope

- Primary model: imagery split → assumed loads → daily capped mass balance → monthly totals. The HMM is a separate rejected diagnostic.
- Annual-fit band: 1.072–1.367 Mt, reproduced by `annual_constrained.py`; fixed yield/scrap, common load and selected event/capacity scenarios. It is not a confidence interval.
- Backtest: reported results only; detailed W1/W2 run tables were absent. See the verification status in `backtest/RESULTS.md`.
- Monitoring waits: run `python presentation/quarto/scripts/monitoring_waits.py` after the original analysis. The committed CSV includes all 184 start dates, including 28 right-censored starts; summary median 24.4 d, p90 32.4 d, maximum observed 34.4 d. This is time to gather eight views, not online alert latency.
- Site-level operator measurements are needed to validate tonnes. National totals and shipping records are context.

## Method walkthrough

Slides 5–9 replace the former six-card pipeline and compact mass balance: overview, pixel-to-proxy extraction, proxy-to-date inference, one-furnace daily arithmetic, then calendar-day aggregation. Native HTML/CSS blocks keep the workflow editable. The diagram follows the supplied vertical reference; the screenshot is not embedded. All example rates come from the central assumptions and are rounded for display. The HMM remains a separate diagnostic alternative.
