# Fos-sur-Mer steel production, July–December 2023

Sentinel-2 analysis of industrial activity and monthly crude-steel scenarios.

The BF1 activity proxy decreases around early September. The central engineering
scenario gives **1.16 Mt** for July–December, with a **0.56–2.32 Mt** scenario range.
These are conditional calculations: no independent monthly production measurements
were available to calibrate or validate tonnage.

## Run

Requires Python 3.11+ and the supplied imagery. Once dependencies are installed,
the analysis runs offline.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -e ".[dev]"
.\.venv\Scripts\python -m qairbon_steel.cli all --config config.example.yaml
```

For imagery stored elsewhere, add `--data "C:\path\to\data"`. Input directories
must follow `YYYYMMDDTHHMMSS/{B01,...,B12,CM}.tif`. Paths in the configuration
resolve relative to the YAML file. Use `--output` to select another result directory.

The `all` command audits images, extracts features, compares models, draws figures,
runs tests, creates the two-page report and writes `outputs/submission.zip`.
Individual commands are `validate-data`, `run`, `report` and `package`.

## Repository

| Directory | Contents |
|---|---|
| `qairbon_steel/` | Analysis, figures, report and CLI |
| `tests/` | Image QA, inference, mass balance and interface tests |
| `metadata/` | Asset geometry, assumptions, sources and access records |
| `docs/` | Methods, ground-truth assessment, validation and provenance |
| `scripts/research/` | Optional source retrieval and metadata preparation |
| `scripts/check_clean_reproduction.py` | Reproduction from archived source |
| `data/` | Unmodified supplied imagery; excluded from the archive |
| `references/` | Local source documents; excluded from the archive |
| `outputs/` | Current results, figures, report and submission archive |

## Results

- `outputs/report.pdf`: two-page English report.
- `outputs/monthly_production_estimates.csv`: six monthly scenarios, coverage,
  optical probabilities, assumptions and QA flags.
- `outputs/satellite_features.csv` and `.parquet`: per-asset image measurements.
- `outputs/model_comparison.csv`: capacity-only baseline, optical-state diagnostic
  and the primary BF1 regime-to-load scenario.
- `outputs/verification.json`: consistency checks, tests and report page count.

The optical-state diagnostic gives 1.63 Mt but retains high anomalies near BF1
despite documented idling. It is rejected as the primary production model.
The capacity-only baseline gives 1.51 Mt at an assumed 75% utilization.
The range includes uncertainty in how optical activity relates to operating load;
it is not a calibrated confidence interval.

The 2.4 Mt company figure covers calendar 2023 and the Mediterranee reporting unit,
including Fos and Saint-Chely finishing. It is annual context, not an H2 target.
The 4 Mt/year nominal capacity reference dates from 2025; its 2023 applicability
is provisional. Separate BF capacities, scrap share, yield and loads remain assumptions.
Full-year imagery downloads require authentication; historical calibration was not fitted.

See [methods](docs/methods_and_assumptions.md),
[ground truth](docs/ground_truth_assessment.md), [validation](docs/validation.md)
and [provenance](docs/provenance.md) for details.

## Checks

```powershell
python -m pytest -q
python -m ruff check qairbon_steel scripts tests
python -m ruff format --check qairbon_steel scripts tests
python scripts/check_clean_reproduction.py --archive outputs/submission.zip --data data
python -m qairbon_steel.cli package --config config.example.yaml
```

Reproduction extracts source without precomputed results, runs the full analysis
and compares eleven tables at tolerance `1e-12`. It reuses the installed dependency
environment and removes its temporary directory. The final packaging command includes
that verification record. Recorded library versions are in `outputs/environment.json`.
# Steel_production
