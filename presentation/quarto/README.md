# QAIrbon presentation

English scientific presentation: **17 main slides and 41 technical appendix slides**, 16:9. The investigation runs from the industrial question to satellite evidence, candidate change, conditional tonnes, sensitivity, validation limits, monitoring and transferability.

## Deliverables

| File | Purpose |
|---|---|
| `slides.qmd` | Editable Quarto slide content and English speaker notes |
| `styles.css` | Shared editorial theme and evidence labels |
| `slides-preview.pdf` | Final complete presentation |
| `presenter_notes.md`, `notes_presentateur.md` | English notes, including caveats and transitions |
| `questions_jury.md` | 27 interview questions and suggested answers |
| `DEFENSE_GUIDE.md` | Six scientific objections: spoken English answers, technical follow-ups, source/code references and reproduction scope |
| `DEFENSE_CHEAT_SHEET.md` | French memory sheet with numbers, limits and short answers |
| `ORAL_SCRIPT.md` | English rehearsal script with a suggested 18:55 allocation, generated from the reviewed notes |
| `speaker_notes.json` | Single source for integrated notes, both Markdown note files and the rehearsal script |
| `SPEAKER_NOTES_REVIEW.md` | Scope, corrections and checks from the complete speaker-note review |
| `FINAL_PROOFREAD.md` | Final 58-page visual and text checklist, corrections and verification scope |
| `AUDIT_V9_CORRECTIONS.md` | Provenance, appendix and PDF-link corrections following the V9 review |
| `ANNUAL_COMPARISON.md` | Annual reporting context, missing independent H1 estimate and H2 validation limits |
| `review/color_rendering_qa.json` | Chromium HTML palette/contrast checks with light and dark system preferences; Firefox is not claimed as tested |
| `EDITORIAL_REVIEW.md` | No-ai-slop copy edits and the five targeted feedback corrections |
| `review/main-contact-sheet.png` | All 17 main slides |
| `review/all-contact-*.jpg` | Complete presentation contact sheets |
| `review/slides/` | Every page at 1600 x 900 |
| `review/plots/` | Nine generated plot previews |
| `CHANGELOG.md` | Story and visualization changes |
| `SCIENTIFIC_QA.md` | Numerical checks and remaining scientific limitations |
| `FIGURE_INVENTORY.md` | Exact figure generators, inputs and final slide locations |
| `data/final/` | Frozen project results, daily contributions, sensitivity and audits |
| `archive/` | Original 39-slide source, supporting notes and baseline figure hashes |

Evidence labels distinguish **MEASURED**, **INFERRED**, **ASSUMED** and **REPORTED**. Measured labels identify extracted radiometric observations, not measured industrial throughput.

## Build the final version

Use the existing project Python environment and Quarto. The renderer additionally uses installed Chrome, Playwright, Pillow and PyMuPDF; it does not migrate the presentation to another framework.

```sh
python -m qairbon_steel.cli all --config config.example.yaml
python scripts/check_reproduction.py --data data
python presentation/quarto/scripts/freeze_final_inputs.py --run outputs
python presentation/quarto/scripts/build_final_figures.py --data data
python presentation/quarto/scripts/assemble_final_deck.py
quarto render presentation/quarto/slides.qmd
python presentation/quarto/scripts/render_review.py
python presentation/quarto/scripts/audit_final_deck.py
```

Open `slides.html` for the editable-source browser presentation; press S for notes. PDF contains the main presentation followed by appendices A–G. Main slides link to their corresponding appendix sections.

For note edits, update `speaker_notes.json` and run the assembler before rendering. Main notes separate speech, visual cues, optional answers and transitions. Suggested timing includes pauses and pointing; it has not been measured in a live rehearsal. Check consistency with `python presentation/quarto/scripts/audit_speaker_notes.py`.

Slide 12 now separates the reported 2023 annual total (2.40 Mt), H1 not independently estimated, and the unchanged H2 conditional scenario (1.16 Mt). The assumed 2.394 Mt annual extension has been withdrawn from the main presentation and active build. Annual reporting cannot validate H2 without independent H1 information and matching industrial boundaries. Notes and audits follow this scope. See `ANNUAL_COMPARISON.md`.

The assembler reuses the archived source for retained supporting slides and writes the current deck and notes. Make lasting main-deck changes in `scripts/assemble_final_deck.py`; chart changes belong in `scripts/build_final_figures.py`. `slides.qmd` is the resulting editable source and may also be edited directly for a one-off revision.

New charts use bundled Inter font outlines for deterministic SVG appearance, while their data and plot definitions remain editable Python/CSV. Slide text uses Inter and Source Serif 4. Inter is bundled under OFL; Source Serif 4 loads through the existing Google Fonts theme, with Georgia fallback offline. The delivered PDF embeds its rendered fonts and needs no connection.

## Runs and provenance

The supplied 73-acquisition pipeline was rerun. The public-rerun observations and summary are retained committed inputs, not new public pixel reprocessing. The two runs have 57 and 50 jointly usable dates, respectively. The two-furnace scatter series and appendix hot-pixel contrast use the public run. The explanatory BF1 rank-series plot on main slide 8, QA cadence and spatial masks use supplied data. Every new figure identifies its run in the deck and inventory.

The primary model uses the imagery-only BF1 candidate date, then assumed capacities, loads, scrap and yield, with a daily site ceiling. Annual production is plausibility context, not a calibration target for the central scenario. The separate annual-constrained experiment can be regenerated with `python presentation/quarto/scripts/annual_constrained.py`.

The historical BF2 backtest remains a reported result: detailed W1/W2 tables and historical input scenes are not committed. Public eight-block p = 0.274 and full prior public sensitivity endpoints are retained with this limitation stated explicitly. See SCIENTIFIC_QA.md.

Original chart/map scripts remain in `scripts/`: `make_figures.py`, `make_main_activity.py`, `make_maps.py`, `make_cover_image.py`, `backtest_summary.py` and `fetch_public_s2.py`. Rebuilding these optional legacy assets can change historical figure files; the final build deliberately retains them unchanged. Historical fetching/backtest instructions are preserved in `archive/previous_readme.md`.

Main slide 10 annotates September’s four pre-switch and 26 post-switch days. Main slide 11 shows the five largest one-input sensitivity spans; the complete ten-input tornado is retained in appendix E7. Total PDF length is 58 pages.

Slides 12–14 separate annual reporting context, observation availability versus detector latency, and the three validation tests. The complete supplied-image acquisition QA timeline is in appendix A4.
