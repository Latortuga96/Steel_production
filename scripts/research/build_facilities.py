"""Derive metadata from cached OSM and explicitly interpreted control patches.

The industrial polygons predate 2023. Controls are drawn from the 8 July 2023
RGB quicklook; neither is certified nonindustrial ground truth.
"""

import json
from pathlib import Path

from shapely.geometry import box, mapping, shape

root = Path(__file__).resolve().parents[2]
elements = json.loads((root / "metadata/osm_facilities_snapshot.json").read_text(encoding="utf-8"))[
    "elements"
]
nodes = {x["id"]: [x["lon"], x["lat"]] for x in elements if x["type"] == "node"}
ways = {x["id"]: x for x in elements if x["type"] == "way"}
features = []
for unit, way_id, label in [
    ("bf1", 104514180, "Blast furnace 1"),
    ("bf2", 104513374, "Blast furnace 2"),
    ("steelshop", 104513411, "Steelshop (BOF area)"),
    ("sinter", 104512928, "Sinter building"),
]:
    w = ways[way_id]
    geom = {"type": "Polygon", "coordinates": [[nodes[n] for n in w["nodes"]]]}
    assert shape(geom).is_valid
    features.append(
        {
            "type": "Feature",
            "geometry": geom,
            "properties": {
                "facility": unit,
                "label": label,
                "role": "industrial",
                "attribution": "mapped building; adjacent thermal process uncertain",
                "source_url": f"https://www.openstreetmap.org/way/{way_id}",
                "geometry_date": w["timestamp"][:10],
                "historical_status": "geometry predates 2023",
                "confidence": "medium",
                "licence": "OpenStreetMap contributors, ODbL",
                "buffer_m": 40 if unit.startswith("bf") else 0,
                "centroid_lon": shape(geom).centroid.x,
                "centroid_lat": shape(geom).centroid.y,
            },
        }
    )
for unit, coords in [
    ("control_west", (4.8668, 43.4378, 4.8678, 43.4388)),
    ("control_east", (4.9005, 43.4356, 4.9015, 43.4366)),
]:
    geom = mapping(box(*coords))
    features.append(
        {
            "type": "Feature",
            "geometry": geom,
            "properties": {
                "facility": unit,
                "label": unit.replace("_", " ").title(),
                "role": "vegetated_reference",
                "source_url": "supplied:data/20230708T102601/B04.tif+B03.tif+B02.tif",
                "geometry_date": "2023-07-08",
                "historical_status": "interpreted from contemporaneous raster",
                "confidence": "low-to-medium",
                "attribution": "unbuilt/vegetated reference inside industrial AOI, not surveyed negative",
                "buffer_m": 0,
                "centroid_lon": shape(geom).centroid.x,
                "centroid_lat": shape(geom).centroid.y,
            },
        }
    )
(root / "metadata/facilities.geojson").write_text(
    json.dumps({"type": "FeatureCollection", "features": features}, indent=2), encoding="utf-8"
)
print("Wrote", len(features), "attributed facility/reference polygons")
