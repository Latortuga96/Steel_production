# Provenance and access

Raw Sentinel-2 TIFFs are immutable. Their hashes, acquisition dates, CRS, transforms, nodata, scale/offset and radiometry are inventoried. Original SAFE metadata/preprocessing history are absent. Reproduction relies on the supplied images, excluded from redistribution in the lightweight archive.

metadata/sources.csv distinguishes complete inspection, cached access, indexed extracts and unavailable originals. It records values, units, periods, reporting boundaries, document pages, publication timing, confidence and usage rights. source_access.csv preserves actual HTTP failures and document hashes. Copyrighted source PDFs remain local, excluded from the archive. Creation timestamps are not asserted to be first publication dates.

OSM building derivatives retain contributors/ODbL attribution, identifiers and dated records. Reference rectangles were interpreted from actual 8 July RGB; they are approximate vegetated areas, not certified negatives. The company's 2025 annotated aerial supports broad layout only. Coke/casting/slag were not precisely geolocated from an ungeoreferenced diagram. assets.geojson records geometry and process-attribution limits.

The selected OSM objects are cached in metadata/osm_facilities_snapshot.json;
scripts/research/build_facilities.py regenerates the geometry. OSM retrieval was
21 October 2026; building edits predate 2023. Interpreted reference patches have
median NDVI of approximately 0.52 west and 0.39 east in the executed analysis.
The 13 October 2023 industry article describes September idling followed by a
decision to keep BF1 idle; publication, continuation and physical onset are distinct.
The worldsteel factsheet gives typical BOF scrap context of 15–25%; the 10% lower
stress is an analyst assumption, not a measured Fos value.

TransitionZero polygons were not obtained or used. Their registration form and CC BY-NC 4.0 terms, with exceptions, were inspected; suitability for this use was not assumed and no form was submitted. GEM's evolving registry is cited with temporal caution. No historical workbook snapshot was obtained; current BOF/BF/EAF fields are not substituted into 2023 accounting.

An actual official H1 catalogue query and HTTP 401 download probe are recorded in historical_access.json. No credentials were read, guessed or packaged. Additional-sensor and annual-emission sources were assessed as potential complementary evidence, not represented as acquired observations or steel labels.
