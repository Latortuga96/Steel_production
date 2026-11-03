# Annual reporting and the H2 model

The original analysis covers July–December 2023: six monthly conditional estimates totaling **1,157,631.587 t** (1.16 Mt). It does not independently estimate January–June production.

Slide 12 separates three quantities and statuses:

| Period | Value | Status |
|---|---:|---|
| January–December 2023 | 2.40 Mt | Published annual crude-steel output, Méditerranée reporting unit |
| January–June 2023 | ? | Not independently estimated in the main analysis |
| July–December 2023 | 1.16 Mt | Conditional model scenario from supplied imagery and industrial assumptions |

The reported total is separate at left; the equal-width calendar halves at right show time coverage, not a measured allocation of the annual total. Neutral grey marks missing H1, petrol blue marks modeled H2, and terracotta marks the validation limit. Annual output alone cannot establish whether the H2 estimate is correct. The reporting unit includes Fos and Saint-Chély finishing; equivalence to the modeled Fos boundary remains unverified. The published total is rounded.

Subtracting modeled H2 from annual reporting produces an implied residual, not an independent H1 estimate. Any H2 choice can be reconciled by changing that residual. The original subtraction figure remains in appendix G3 only as a qualified diagnostic, not validation.

## What would improve the comparison

Sentinel-2 archives exist before July. The main analysis has not processed them into an independent H1 production scenario. The separate historical BF2 backtest is not a full-year production estimate and is not fully reproduced in this repository.

A future extension should analyze January–June imagery with industrial assumptions fixed before comparing annual output, then sum the twelve monthly scenarios. Matching reporting boundaries must also be established. Even a close annual total would not prove monthly accuracy or calibrate loads from SWIR.

## Withdrawn experiment

The previous revision added an assumption-only H1 extension (1.236 Mt) to H2, producing 2.394 Mt. It was post hoc, used no H1 satellite timing, and did not establish independent H1 accuracy. Its near match to 2.40 Mt should not be presented as validation. It has been removed from the main slide and active build/audit. Historical outputs are retained in `archive/withdrawn_annual_extension/`; its generator is available in Git history at commit `832e165`.

## Verification

The deck audit checks the reported source link, H1 unknown label, H2 total and absence of the withdrawn annual totals on slide 12. Original H2 daily/monthly accounting, original figures and scientific inputs remain unchanged. Speaker notes, PDF layout and HTML contrast are checked separately.
