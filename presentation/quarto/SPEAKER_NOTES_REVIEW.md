# Speaker-note review — 4 November 2026

## V9 audit follow-up — 4 November 2026

Corrected dataset provenance, retained/rerun status, three PDF destinations, H1 subtraction wording, capacity-assumption context, control specificity limits and direct source links. Harmonized D1 with the two-input mass balance; flagged the unverified 2021 value and clarified scenario segments and proposed thermal-sensor resolution. Notes and generated deliverables updated. Scope, page-by-page changes and verification limits: `AUDIT_V9_CORRECTIONS.md`. Earlier entries below describe preceding revisions.

Current scope correction — 4 November 2026: Slide 12 now separates the reported 2023 annual total (2.40 Mt), H1 not independently estimated, and the unchanged H2 conditional scenario (1.16 Mt). The assumed 2.394 Mt annual extension has been withdrawn from the main presentation and active build. Annual reporting cannot validate H2 without independent H1 information and matching industrial boundaries. Notes and audits follow this scope. See `ANNUAL_COMPARISON.md`.

Subsequent slide 12 revision: the annual comparison now shows reported 2022–2024 bars and a separately labeled conditional 2023 split. Its speech, pointing cue, technical backup and appendix G3 answer were updated through the same JSON source. The 18:55 suggested allocation is unchanged. The visible-body comparison described below refers to the preceding complete review; this subsequent revision changes slide 12 only.

All 58 slide notes were read against the current presentation. The 17 main-slide speeches were rewritten; all 41 appendix answers were reviewed, with corrections where needed. The slide 13 acquisition calendar was restored at the user's request, and slide 14 now uses three plain-language questions with the records and checks each needs.

## What changed in the notes

- Slide 5 now leads to the methodology overview on slide 6, then the extraction on slide 7.
- Slides 3–4 identify the displayed bands and distinguish the composite from the separately calculated B12−B11 indicator. SWIR brightness is not presented as calibrated temperature or production.
- Slide 8 explains ranking, date scanning and statistical checks before its BF1 application. It distinguishes supplied normalized ranks from the public raw-value series on slide 5. The 4–6 September bracket and limited statistical support remain explicit.
- Slides 9–10 distinguish candidate timing from assumed load magnitude. September's four before-switch and 26 after-switch days are exact calendar-scenario counts, not observed furnace-state durations. Appendix D3 no longer describes them as rounded durations from an exact event time.
- Slide 11 walks through the BF2 55/75/90% example before reading the five sensitivity bars; E7 holds all ten factors. Endpoint spans are not confidence intervals or prediction errors.
- Slide 12 distinguishes annual reporting, modeled H2 output and H1 not independently estimated. The subtraction remains only in appendix G3. Matching reporting boundaries have not been established.
- Slide 13 explains every row and symbol in the restored calendar, then distinguishes observation gaps, eight-future-view collection time and unmeasured alert delay. Appendix A2 no longer refers to an absent main calendar.
- Slide 14 reads across the three question/record/check rows. Detailed metrics, causal replay and control checks are in the notes, rather than crowding the slide.
- Slide 15 separates calibration, freezing and reserved-plant evaluation. Required production records are proposed inputs, not available data. Slide 16 preserves the requested closing quotation with a candidate-date qualification and a reminder that timing also affects total output.
- Appendix answers preserve supplied/public-run differences, radiance/reflectance distinctions, HMM limitations, source provenance, and the scope of previous reproduction checks.

## One source for delivery

`speaker_notes.json` is now the source for integrated Reveal notes, both Markdown note files and `ORAL_SCRIPT.md`. Run `scripts/assemble_final_deck.py` after editing it. Each main slide separates speech, visual cue, optional answer and transition. The assembler removes the need to maintain conflicting inline note copies.

The suggested allocation is **18:55** for 17 slides, including pauses and pointing. It is not a measured rehearsal duration. Optional answers and appendix discussion are outside that schedule. Per-slide word counts and suggested allocations are in `review/speaker_notes_audit.json`.

## Verification

The review compares all generated note blocks with the JSON, checks duplicate Markdown files, sequential timing, all 41 appendix keys and deterministic regeneration. Visible slide bodies were compared with the pre-review source: only slides 13 and 14 changed. The complete 58-page deck was rendered, and the two changed slides inspected visually. The presentation audit checks page count, layout bounds, links, image availability, original figure hashes and existing numerical accounting. Previous software-test and source-copy reproduction results remain previous results; the scientific pipeline was not rerun for these editorial changes.
