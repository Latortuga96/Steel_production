# Speaker-note review — 4 November 2026

Latest slide 12 revision: the main comparison now uses a full-year H1 engineering extension plus original H2 versus annual reported output. The old residual is retained only as an appendix diagnostic. Speech and backup were updated again; details are in `ANNUAL_COMPARISON.md`. The earlier revision history below describes superseded layouts.

Subsequent slide 12 revision: the annual comparison now shows reported 2022–2024 bars and a separately labeled conditional 2023 split. Its speech, pointing cue, technical backup and appendix G3 answer were updated through the same JSON source. The 18:55 suggested allocation is unchanged. The visible-body comparison described below refers to the preceding complete review; this subsequent revision changes slide 12 only.

All 58 slide notes were read against the current presentation. The 17 main-slide speeches were rewritten; all 41 appendix answers were reviewed, with corrections where needed. The slide 13 acquisition calendar was restored at the user's request, and slide 14 now uses three plain-language questions with the records and checks each needs.

## What changed in the notes

- Slide 5 now leads to the methodology overview on slide 6, then the extraction on slide 7.
- Slides 3–4 identify the displayed bands and distinguish the composite from the separately calculated B12−B11 indicator. SWIR brightness is not presented as calibrated temperature or production.
- Slide 8 explains ranking, date scanning and statistical checks before its BF1 application. It distinguishes supplied normalized ranks from the public raw-value series on slide 5. The 4–6 September bracket and limited statistical support remain explicit.
- Slides 9–10 distinguish candidate timing from assumed load magnitude. September's four before-switch and 26 after-switch days are exact calendar-scenario counts, not observed furnace-state durations. Appendix D3 no longer describes them as rounded durations from an exact event time.
- Slide 11 walks through the BF2 55/75/90% example before reading the five sensitivity bars; E7 holds all ten factors. Endpoint spans are not confidence intervals or prediction errors.
- Slide 12 distinguishes annual reporting, modeled H2 output and the conditional H1 subtraction. Matching reporting boundaries have not been established.
- Slide 13 explains every row and symbol in the restored calendar, then distinguishes observation gaps, eight-future-view collection time and unmeasured alert delay. Appendix A2 no longer refers to an absent main calendar.
- Slide 14 reads across the three question/record/check rows. Detailed metrics, causal replay and control checks are in the notes, rather than crowding the slide.
- Slide 15 separates calibration, freezing and reserved-plant evaluation. Required production records are proposed inputs, not available data. Slide 16 preserves the requested closing quotation with a candidate-date qualification and a reminder that timing also affects total output.
- Appendix answers preserve supplied/public-run differences, radiance/reflectance distinctions, HMM limitations, source provenance, and the scope of previous reproduction checks.

## One source for delivery

`speaker_notes.json` is now the source for integrated Reveal notes, both Markdown note files and `ORAL_SCRIPT.md`. Run `scripts/assemble_final_deck.py` after editing it. Each main slide separates speech, visual cue, optional answer and transition. The assembler removes the need to maintain conflicting inline note copies.

The suggested allocation is **18:55** for 17 slides, including pauses and pointing. It is not a measured rehearsal duration. Optional answers and appendix discussion are outside that schedule. Per-slide word counts and suggested allocations are in `review/speaker_notes_audit.json`.

## Verification

The review compares all generated note blocks with the JSON, checks duplicate Markdown files, sequential timing, all 41 appendix keys and deterministic regeneration. Visible slide bodies were compared with the pre-review source: only slides 13 and 14 changed. The complete 58-page deck was rendered, and the two changed slides inspected visually. The presentation audit checks page count, layout bounds, links, image availability, original figure hashes and existing numerical accounting. Previous software-test and source-copy reproduction results remain previous results; the scientific pipeline was not rerun for these editorial changes.
