# Annual comparison added on 4 November 2026

The original satellite-timed model covers **July–December 2023**, with six monthly estimates totaling **1,157,631.587 t**. It does not cover three quarters or a full year. Slide 10 now names the six-month period explicitly.

The previous main-slide residual was annual reported output minus modeled H2. That arithmetic did not create an independent H1 estimate. It has been removed from the main slide. The original figure remains in appendix G3, explicitly labeled as a separate subtraction diagnostic.

## New full-year scenario

`scripts/annual_extension.py` calculates H1 daily from explicit industrial assumptions, then adds the unchanged original H2 daily series. The **2.4 Mt annual reported total is not an input to this calculation**. The extension is nevertheless post hoc: it was added with the annual report already known. It is not blind validation or a new full-year satellite prediction.

For the central extension:

- BF1 stays at the existing 75% assumed load throughout January–June: 181 days.
- BF2 has zero assumed load in January–March and 75% from **1 April**: 91 active-load days. The report supplies April as the restart month; the first day, immediate return to full assumed load and zero preceding production are conventions.
- Per-furnace hot-metal capacity, scrap share of metallic charge, metallic yield and daily site ceiling are unchanged from `metadata/assumptions.yaml`. Apply the cap daily before summing.
- No satellite timing is used for H1 in this extension. No load, capacity or restart day is fitted numerically to annual output.

| Component | Period | Tonnes | Basis |
|---|---|---:|---|
| H1 extension | January–June | 1,236,164.384 | Assumed loads and reported restart month; day assumed |
| Original H2 | July–December | 1,157,631.587 | Existing satellite candidate timing + industrial assumptions |
| Full-year scenario | January–December | **2,393,795.971** | Sum of the two components |
| Published annual total | January–December | **2,400,000** | Rounded Méditerranée reporting-unit output |

At fixed other inputs, placing the BF2 restart on any date from 1–30 April gives **2,261,999.033–2,393,795.971 t** annually. This is sensitivity to that date alone, not a confidence interval or a complete uncertainty range. The chosen central date is the earliest date in the reported month and therefore the highest total in this date-only range.

The report rounds production to 0.1 Mt. Its unit includes Fos and Saint-Chély finishing; equivalence to the modeled site boundary remains unverified. A close annual total cannot establish monthly accuracy, satellite-to-load calibration or reliable event detection. No precise percentage-accuracy claim is justified.

## Reproduce and check

Run `python presentation/quarto/scripts/annual_extension.py`, or run the slide assembler, which calls that generator. Outputs: `data/annual_extension_daily.csv` (365 days), `data/annual_extension_monthly.csv` (12 months), and `data/annual_extension_summary.json` (assumptions, hashes and all 30 restart-date totals).

The generator checks the central H1 sum against a closed-form furnace-day calculation. The deck audit verifies daily/monthly/full-year sums, all annual graph values/scale widths, and equality of every H2 daily output with the original frozen table. The primary scenario, original scientific inputs and original figures remain unchanged. The separate annual-constrained fit is a different experiment that does use annual output and is not the annual estimate shown here.
