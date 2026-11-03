# Backtest results (pre-registered in PREREGISTRATION.md, commit b5ac00a)

## Verification status

These are the results recorded on the Claude branch, not independently reproduced in the correction pass.
The committed figure and this account are available, but the underlying W1/W2 run tables and
`data/backtest_summary.json` / `data/backtest_observations.csv` were not committed.
Archive those files and each run's `imagery_only_changes.json`, `observations.csv`, input inventory
and configuration hashes before treating the numerical backtest as reproducible evidence.
The current presentation explicitly labels this evidence as reported. It does not validate tonnes.

Data: 109 public Sentinel-2 L2A acquisitions, 1 Oct 2022 – 30 Jun 2023, tile 31TFJ. Settings exactly as pre-registered.
The `run` command stops at the production step (written for July–December 2023) after the change-detection
outputs are saved; only those outputs are evaluated.

| Window | Event (documented month) | BF2 detected split | Direction | ΔBIC | Block p | Usable BF2 dates | Detection | Dating (± 15 d) |
|---|---|---|---|---|---|---|---|---|
| W1 | BF2 idled (Dec 2022) | 14 Dec 2022 (views 10–18 Dec) | decrease 0.551 → 0.010 | 21.0 | 0.014 | 23 | pass | pass |
| W2 | BF2 restart (Apr 2023) | 5 Apr 2023 (views 2–9 Apr) | increase 0.009 → 0.358 | 5.6 | 0.19 | 24 | pass | pass |

**False alarms (pre-registered: BF1, sinter, both vegetated controls, in each window):**
- BF1: no change preferred in W1 and W2.
- Sinter: no change preferred in W1 and W2.
- Control west: flagged in W1 (14 Dec, decrease); not in W2.
- Control east: flagged in W1 (6 Jan) and W2 (13 May).
- Total: 3 of 8 non-event series flagged, all on vegetated controls; 0 of 4 on industrial non-event zones.

**Exploratory (not pre-registered):**
- Absolute median shifts: controls 0.003–0.008, sinter ≤ 0.005, BF2 0.35–0.54. BF1 shows large but non-significant swings (0.34 and 0.68),
  so amplitude alone would not separate events from ordinary BF1 variability.
- Dates with hot pixels in the zone, using the detected splits as period limits: BF2 8/10 → 1/21 → 10/16;
  BF1 3/10 → 12/18 → 8/13; sinter and both controls 0 on every date.

**Reading.** The unchanged pipeline dated both documented BF2 events within days, with no false alarm on industrial
zones. The restart has weak statistical support, and the detector still flags vegetated controls, so its false-alarm
rate on quiet surfaces is not controlled. This tests dating, not tonnes. The analyst knew the event months.

**Caveats raised by the expert panel (all verified):**
- *Dating is weak evidence by design.* With ≥ 8 usable views per side, the W1 split could only fall between 25 Nov 2022 and
  19 Jan 2023, nearly all inside the pass interval; the W2 split (5 Apr) is the earliest date the 8-view rule allows.
  The informative results are the direction and strength of the changes, not the dates.
- *Pass rule.* Detection was judged on BIC (pre-registered). Under p < 0.05 the restart (p 0.19) would fail.
- *Same-day control shift.* Control west splits on 14 Dec 2022 like BF2, with a tiny shift (0.014 → 0.011).
- *Steelshop (not pre-registered).* Flagged in W2 on 25 Apr 2023 (0.058 → 0.493), consistent with hot metal returning after the BF2 restart.
- *Winter coverage.* Both furnaces usable on 35–37 % of dates (median gap 5–6 d, longest 15–22 d), against 78 % in Jul–Dec 2023.
- *Download script.* A retry for transient read errors was added after pre-registration (commit 5d5343c); it does not change which scenes are selected.
