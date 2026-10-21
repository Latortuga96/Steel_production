# Reference register

Accessed 21 October 2026. Observations are from 2023; later sources are used only for method context, not as evidence of 2023 operating conditions.

1. **ArcelorMittal, 2023 annual report** (company-authored primary evidence; downloaded from a public mirror):
   https://cdn.financialreports.eu/financialreports/media/filings/2267/2024/10-K/2267_10-k_2024-03-27_6b7bea0c-a2e9-4564-8bb6-e4f751ceef12.pdf
   - Local verified copy: `annual_report_2023.pdf`, 299 PDF pages. Printed and PDF page numbers agree for the relevant pages.
   - Page 97: ArcelorMittal Mediterranee, Fos-sur-Mer and Saint-Chely, 2.4 million tonnes crude steel produced in 2023; this is actual annual output, not nameplate capacity.
   - Page 99: Fos is the steelmaking plant; Saint-Chely is a finishing facility. BF2 restarted during April 2023 after idling in December 2022. BF1 idled during September 2023.
   - The report gives months, not exact days; 15 April and the satellite split on 5 September are modeling choices.
   - Equivalent corporate report URL (403 for direct download in this environment): https://corporate.arcelormittal.com/media/qwghoup1/annual-report-2023_combined.pdf
   - Corporate factbook search results corroborated 2.4 Mt, but direct factbook downloads failed (403/404); no downloaded factbook is claimed.

2. **OpenStreetMap contributors, furnace footprints**, ODbL:
   - BF1: https://www.openstreetmap.org/way/104514180
   - BF2: https://www.openstreetmap.org/way/104513374
   - JSON API snapshots: `osm_bf1.json`, `osm_bf2.json`; both way version 4, last edited 4 January 2018; nodes date from 2011. Thus these furnace geometries predate the 2023 study. Snapshot retrieval was in 2026.
   - https://www.openstreetmap.org/copyright and https://opendatacommons.org/licenses/odbl/1-0/
   - Polygons represent mapped buildings, not independently surveyed open casting areas. Buffer sensitivity is material. The translated roof control is a heuristic spatial comparator, not labeled negative ground truth.

3. **TransitionZero**, original steel-monitoring methodology description:
   https://www.transitionzero.org/insights/steel-data-explainer
   - Supports unit-level SWIR hotspot monitoring and careful subasset polygons for BF-BOF facilities. This project does not claim to reproduce its proprietary throughput calibration or performance.

4. **AIST Hotarea-hil**, original technical documentation:
   https://gsvrg.ipri.aist.go.jp/doc/hotarea-hil/en/manual.html
   - Explains anomalous SWIR contributions from hot sources against reflected solar background. The project's thresholds are transparent study heuristics, not AIST-validated steel-production thresholds.

5. **Copernicus SentiWiki**, original product documentation:
   https://sentiwiki.copernicus.eu/web/s2-products
   - L2A surface-reflectance bands omit B10; native band resolution is heterogeneous. Post-2022 raw L2A digital numbers require metadata offsets, but supplied floating-point GeoTIFFs already contain scaled reflectances. No raw-DN offset is applied again. The original SAFE metadata and saturation flags are absent.

## Brief and image provenance

`instructions.pdf` requires a small Python project and a report of no more than two pages answering production, quality assurance, monitoring frequency, limitations and generalization. All 949 provided GeoTIFFs are indexed with SHA-256 in `output/input_manifest.csv`. The pipeline reads all 12 spectral-band files for input QA; it derives activity from B12/B11 and uses B8A/B02 for additional cloud checks. The report distinguishes measured inputs, analyst assumptions and extrapolated tonnage.

`relevant_annual_report_pages.txt` is an intermediate text extraction of page 99, retained locally to assist source checking. It is not a separately published source and is excluded from the delivery archive.
