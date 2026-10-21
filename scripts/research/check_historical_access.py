"""Check official historical catalogue and unauthenticated imagery access.

Save a reproducible query and returned product metadata. No credentials are
read, guessed or written. A failed download is an input blocker, not imagery.
"""

import json
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path


def main():
    root = Path(__file__).resolve().parents[2]
    query = "Collection/Name eq 'SENTINEL-2' and contains(Name,'MSIL2A') and ContentDate/Start gt 2023-01-01T00:00:00.000Z and ContentDate/Start lt 2023-07-01T00:00:00.000Z and OData.CSC.Intersects(area=geography'SRID=4326;POINT(4.889 43.434)')"
    url = "https://catalogue.dataspace.copernicus.eu/odata/v1/Products?" + urllib.parse.urlencode(
        {"$filter": query, "$top": 1, "$count": "true"}
    )
    record = {
        "accessed_utc": datetime.now(timezone.utc).isoformat(),
        "catalogue_query": url,
        "requested_period": "2023-01-01/2023-06-30",
        "downloaded_satellite_pixels": False,
    }
    try:
        with urllib.request.urlopen(url, timeout=45) as response:
            catalog = json.load(response)
        record["catalogue_status"] = "retrieved"
        record["product_count"] = catalog.get("@odata.count")
        record["sample_products"] = catalog.get("value", [])
        if catalog.get("value"):
            product = catalog["value"][0]["Id"]
            download = (
                f"https://download.dataspace.copernicus.eu/odata/v1/Products({product})/$value"
            )
            record["download_url"] = download
            # Request just one byte; some gateways do not implement HEAD.
            request = urllib.request.Request(download, headers={"Range": "bytes=0-0"})
            try:
                with urllib.request.urlopen(request, timeout=30) as response:
                    record["download_status"] = response.status
                    record["probe_bytes_read"] = len(response.read(1))
            except Exception as exc:
                record["download_error"] = str(exc)
    except Exception as exc:
        record["catalogue_status"] = "unavailable"
        record["access_error"] = str(exc)
    record["impact"] = (
        "No aligned H1/multi-year pixels available locally; no full-year satellite reconstruction or historical M2 fit is claimed."
    )
    target = root / "metadata" / "historical_access.json"
    target.write_text(json.dumps(record, indent=2), encoding="utf-8")
    print(json.dumps(record, indent=2))


if __name__ == "__main__":
    main()
