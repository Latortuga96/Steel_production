# Steel production at Fos-sur-Mer

This project uses Sentinel-2 images to study steelmaking activity from July to December 2023.
It calculates monthly crude steel scenarios from image measurements and stated engineering assumptions.

The central scenario gives 1.16 million tonnes for the six months.
The scenario range is 0.56 to 2.32 million tonnes.
Monthly production records were unavailable, so the project cannot establish the accuracy of these quantities.

## Read the results

| File | Contents |
|---|---|
| [Report](outputs/report.pdf) | Two-page English report with methods, results and limits |
| [Monthly estimates](outputs/monthly_production_estimates.csv) | Six monthly scenarios, image coverage, assumptions and quality flags |
| [Model comparison](outputs/model_comparison.csv) | Results from the capacity baseline and the two activity models |
| [Image coverage](outputs/coverage.csv) | Number of usable observations and time between observations |

The activity signal near blast furnace 1 decreases in early September.
The primary scenario assigns a lower furnace load after this change.
An alternative optical model still detects heat after the documented idling.
The report explains why this model cannot directly measure production.

## Install

Use Python 3.11 or later.
Open a terminal in the project directory.

1. Create a virtual environment.

   ```sh
   python -m venv .venv
   ```

2. Activate the environment with the command for your system.

   | System | Command |
   |---|---|
   | Windows PowerShell | `.\.venv\Scripts\Activate.ps1` |
   | Linux or macOS | `. .venv/bin/activate` |

3. Install the project and development tools.

   ```sh
   python -m pip install -e ".[dev]"
   ```

## Run the analysis

The repository does not include the satellite images.
Use the original images supplied with the assessment.
Each acquisition folder must have the name `YYYYMMDDTHHMMSS`.
It must contain the 12 spectral bands and `CM.tif`.
The bands are B01 through B09, B8A, B11 and B12.
There is no B10 image.

1. Put the acquisition folders in `data/`, or select another directory with `--data`.
2. Run the full analysis.

   ```sh
   python -m qairbon_steel.cli all --config config.example.yaml
   ```

The command checks the images, calculates the scenarios, creates figures, runs tests and writes the report.
Results go to `outputs/`.
The analysis runs offline after installation.
Paths in the configuration are relative to the configuration file.

## Check the project

Run these commands from the activated environment.

```sh
python -m pytest -q
python -m ruff check qairbon_steel scripts tests
python -m ruff format --check qairbon_steel scripts tests
python scripts/check_reproduction.py --data data
```

The reproduction check copies the source into an empty temporary directory.
It runs the analysis and compares eleven result tables with a numerical tolerance of `1e-12`.
It uses the installed dependencies and removes the temporary directory after the check.

## Code and evidence

| Directory | Contents |
|---|---|
| `qairbon_steel/` | Image checks, measurements, models, figures and report generation |
| `tests/` | Tests for image processing, state inference and metallic mass balance |
| `metadata/` | Facility geometry, source records and engineering assumptions |
| `docs/` | Methods, validation, source evidence and known limits |
| `scripts/research/` | Optional tools to retrieve sources and prepare metadata |

Git stores the source and the four result files linked above.
Raw images, downloaded documents, temporary files and other generated results remain local.

See the [methods](docs/methods_and_assumptions.md),
[ground truth assessment](docs/ground_truth_assessment.md),
[validation](docs/validation.md) and [source records](docs/provenance.md) for the full evidence.

The 2.4 million tonnes reported for 2023 cover the full year and the Mediterranee reporting unit.
The model uses this figure only as context.
The 4 million tonnes per year capacity reference dates from 2025.
Its use for 2023 remains an assumption.
Earlier satellite data require authenticated downloads, so the project does not fit a historical production model.
