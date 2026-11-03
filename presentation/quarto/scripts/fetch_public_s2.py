"""Download Fos-sur-Mer crops of the public Sentinel-2 L2A archive (AWS, Element 84 COGs).

The project's own images are not in the repository. This script rebuilds an
equivalent input folder from the open archive so the slides can show real maps
and image chips, and so the pipeline can be rerun on public data.

    python presentation/quarto/scripts/fetch_public_s2.py --out /tmp/s2/data

Each acquisition becomes <out>/<YYYYMMDDTHHMMSS>/ with B01..B12 (float32
reflectance = DN / 10000; the archive already removes the 1000 DN offset) and
CM.tif (1 = cloud, cirrus or cloud shadow from the L2A scene classification).
Duplicate reprocessings of one date keep the item with the least cloud.
"""

from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import re
import time
import urllib.request
from pathlib import Path

import numpy as np
import rasterio
from rasterio.windows import from_bounds
from pyproj import Transformer

BUCKET = "https://sentinel-cogs.s3.us-west-2.amazonaws.com/"
TILE = "sentinel-s2-l2a-cogs/31/T/FJ"
BANDS = ["B01", "B02", "B03", "B04", "B05", "B06", "B07", "B08", "B8A", "B09", "B11", "B12"]
# Site window in lon/lat: furnaces, steelshop, sinter plant, controls and background rings.
AOI = (4.850, 43.418, 4.922, 43.458)
CLOUD_SCL = {3, 8, 9, 10}


def months_between(start: str, end: str) -> list[tuple[int, int]]:
    """Inclusive list of (year, month) from YYYY-MM to YYYY-MM."""
    y, m = map(int, start.split("-"))
    y_end, m_end = map(int, end.split("-"))
    out = []
    while (y, m) <= (y_end, m_end):
        out.append((y, m))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def list_items(start: str = "2023-07", end: str = "2023-12") -> list[dict]:
    items = []
    for year, month in months_between(start, end):
        url = f"{BUCKET}?list-type=2&prefix={TILE}/{year}/{month}/&delimiter=/"
        text = urllib.request.urlopen(url, timeout=60).read().decode()
        for prefix in re.findall(r"<Prefix>([^<]+_L2A/)</Prefix>", text):
            name = prefix.rstrip("/").split("/")[-1]
            meta = json.loads(urllib.request.urlopen(BUCKET + prefix + name + ".json", timeout=60).read())
            props = meta["properties"]
            items.append({"prefix": prefix, "datetime": props["datetime"], "cloud": props["eo:cloud_cover"]})
    best: dict[str, dict] = {}
    for item in items:
        day = item["datetime"][:10]
        if day not in best or item["cloud"] < best[day]["cloud"]:
            best[day] = item
    return sorted(best.values(), key=lambda i: i["datetime"])


def utm_bounds(crs) -> tuple[float, float, float, float]:
    tr = Transformer.from_crs(4326, crs, always_xy=True)
    xs, ys = tr.transform([AOI[0], AOI[2], AOI[0], AOI[2]], [AOI[1], AOI[1], AOI[3], AOI[3]])
    pad = 60
    return (min(xs) // 60 * 60 - pad, min(ys) // 60 * 60 - pad, max(xs) // 60 * 60 + pad, max(ys) // 60 * 60 + pad)


def crop(url: str, bounds, attempts: int = 4) -> tuple[np.ndarray, dict]:
    """Windowed read of a remote COG, retried on transient network errors."""
    for attempt in range(attempts):
        try:
            return _crop_once(url, bounds)
        except rasterio.errors.RasterioIOError:
            if attempt == attempts - 1:
                raise
            time.sleep(2 ** (attempt + 1))


def _crop_once(url: str, bounds) -> tuple[np.ndarray, dict]:
    with rasterio.open(url) as src:
        win = from_bounds(*bounds, transform=src.transform).round_offsets().round_lengths()
        data = src.read(1, window=win)
        profile = {
            "driver": "GTiff", "height": data.shape[0], "width": data.shape[1], "count": 1,
            "crs": src.crs, "transform": src.window_transform(win), "compress": "deflate",
        }
    return data, profile


def fetch(item: dict, out: Path) -> str:
    stamp = item["datetime"][:19].replace("-", "").replace(":", "")
    folder = out / stamp
    if (folder / "CM.tif").exists():
        return stamp + " cached"
    folder.mkdir(parents=True, exist_ok=True)
    base = BUCKET + item["prefix"]
    with rasterio.open(base + "B12.tif") as ref:
        bounds = utm_bounds(ref.crs)
    for band in BANDS:
        data, profile = crop(base + f"{band}.tif", bounds)
        refl = np.where(data == 0, np.nan, data / 10000.0).astype("float32")
        profile.update(dtype="float32", nodata=float("nan"))
        with rasterio.open(folder / f"{band}.tif", "w", **profile) as dst:
            dst.write(refl, 1)
    scl, profile = crop(base + "SCL.tif", bounds)
    cm = np.isin(scl, list(CLOUD_SCL)).astype("uint8")
    profile.update(dtype="uint8", nodata=None)
    with rasterio.open(folder / "CM.tif", "w", **profile) as dst:
        dst.write(cm, 1)
    return stamp


def safe_fetch(item: dict, out: Path) -> str:
    """Fetch one acquisition; report a failure instead of stopping the whole run."""
    try:
        return fetch(item, out)
    except Exception as exc:  # noqa: BLE001 - one bad scene must not stop the others
        return f"FAILED {item['datetime'][:10]}: {exc}"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--start", default="2023-07", help="first month, YYYY-MM")
    parser.add_argument("--workers", type=int, default=8, help="parallel downloads")
    parser.add_argument("--end", default="2023-12", help="last month, YYYY-MM (inclusive)")
    args = parser.parse_args()
    items = list_items(args.start, args.end)
    print(f"{len(items)} unique acquisition dates")
    with cf.ThreadPoolExecutor(args.workers) as pool:
        for result in pool.map(lambda i: safe_fetch(i, args.out), items):
            print(result, flush=True)


if __name__ == "__main__":
    main()
