# Pre-registered backtest on documented BF2 events (written before any 2022–23 image was downloaded)

**Purpose.** The only performance test available without production labels: can the unchanged pipeline date two
documented blast-furnace events it was not built on? This is not blind (the event months are known), so every
setting and every success criterion is fixed here, before looking at the data.

**Events (metadata/operational_events.csv, month precision):** BF2 idled in December 2022; BF2 restarted in April 2023.

**Data.** Public Sentinel-2 L2A COGs (Element 84, AWS), tile 31TFJ, fetched with
`scripts/fetch_public_s2.py --start 2022-10 --end 2023-06`; cloud mask from L2A scene classes 3, 8, 9, 10;
one item per day (least tile cloud). Same crop and processing as the July–December rerun.

**Method.** `python -m qairbon_steel.cli run` with `config.example.yaml` unchanged except `start` and `end_exclusive`.
Feature `topk_background_excess`, 40 m buffer, ≥ 8 views per segment, 499 block permutations (blocks of 4),
seed 42. One change point per window, so each event gets its own window:

| Window | Period | Event | Expected at BF2 |
|---|---|---|---|
| W1 | 2022-10-01 → 2023-02-15 | BF2 idled, Dec 2022 | decrease |
| W2 | 2023-02-15 → 2023-07-01 | BF2 restart, Apr 2023 | increase |

**Success criteria, per window.**
1. *Detection:* BF2 status `candidate` (BIC prefers a change) with the expected direction.
2. *Dating:* change date within the documented month ± 15 days (W1: 16 Nov 2022 – 15 Jan 2023; W2: 17 Mar – 15 May 2023).
3. *False alarms:* report the status of BF1 (no documented event in either window), sinter, and both vegetated controls.
   Any of these flagged `candidate` counts as a false alarm.

**Reported regardless of outcome.** Usable dates per window, BF2 split date, direction, ΔBIC, block-permutation p,
and the false-alarm count. No setting will be changed after seeing the results; any extra analysis will be labelled
exploratory.
