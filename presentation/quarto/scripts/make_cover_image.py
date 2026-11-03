"""Render a real SWIR composite from the supplied 8 July 2023 acquisition.

Usage: python presentation/quarto/scripts/make_cover_image.py --data data
The UTM31N display grid uses 20 m cells. This is a display asset only, with
fixed B12/B11/B8A stretches; it is not temperature or a new analysis output.
"""

import argparse
from pathlib import Path

import numpy as np
import rasterio
from PIL import Image
from rasterio.warp import Resampling, calculate_default_transform, reproject


def main():
    root = Path(__file__).resolve().parents[3]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=root / "data")
    args = parser.parse_args()
    scene = args.data / "20230708T102601"
    with rasterio.open(scene / "B12.tif") as ref:
        grid, width, height = calculate_default_transform(
            ref.crs, "EPSG:32631", ref.width, ref.height, *ref.bounds, resolution=20
        )
    channels = []
    for band, scale in [("B12", 0.55), ("B11", 0.45), ("B8A", 0.40)]:
        image = np.full((height, width), np.nan, dtype="float32")
        with rasterio.open(scene / f"{band}.tif") as src:
            reproject(
                source=rasterio.band(src, 1),
                destination=image,
                src_transform=src.transform,
                src_crs=src.crs,
                src_nodata=src.nodata,
                dst_transform=grid,
                dst_crs="EPSG:32631",
                dst_nodata=np.nan,
                resampling=Resampling.average,
            )
        channels.append(np.clip(image / scale, 0, 1))
    rgb = np.stack(channels, axis=-1)
    alpha = np.isfinite(rgb).all(axis=-1).astype("uint8") * 255
    rgba = np.dstack([(np.nan_to_num(rgb) * 255).astype("uint8"), alpha])
    target = Path(__file__).resolve().parents[1] / "figures/cover_swir.png"
    Image.fromarray(rgba).save(target)
    print(f"Saved {target.name}: {width} x {height}; actual supplied Sentinel-2 L2A data")


if __name__ == "__main__":
    main()
