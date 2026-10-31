"""Maps and image chips for the study-area and results slides.

    python presentation/quarto/scripts/make_maps.py --data /tmp/s2/data

--data is the folder written by fetch_public_s2.py (public Sentinel-2 L2A crops).
Natural Earth outlines and one regional true-colour view are downloaded and cached
in --cache. Outputs go to presentation/quarto/figures/.
"""

from __future__ import annotations

import argparse
import json
import urllib.request
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.patheffects as pe  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import rasterio  # noqa: E402
from matplotlib.patches import Polygon, Rectangle  # noqa: E402
from pyproj import Transformer  # noqa: E402
from rasterio.windows import from_bounds  # noqa: E402

REPO = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parents[1] / "figures"

PAPER = "#F7F5F0"
INK = "#141B2D"
MUTED = "#5B6372"
HEAT = "#C2410C"
COOL = "#2563A6"

plt.rcParams.update(
    {
        "font.family": ["Inter", "DejaVu Sans"],
        "font.size": 18,
        "svg.fonttype": "none",
        "figure.facecolor": "none",
        "axes.facecolor": "none",
    }
)

NE_URL = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_admin_0_countries.geojson"
TCI_URL = (
    "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/31/T/FJ/2023/7/"
    "S2A_31TFJ_20230708_0_L2A/TCI.tif"
)
REGION = (4.70, 43.33, 5.10, 43.56)
SITE_LONLAT = (4.889, 43.437)
HALO = [pe.withStroke(linewidth=4, foreground="#10182b")]
HALO_LIGHT = [pe.withStroke(linewidth=4, foreground=PAPER)]

LABELS = {
    "bf1": "BF1",
    "bf2": "BF2",
    "steelshop": "Steelshop",
    "sinter": "Sinter plant",
    "control_west": "Control W",
    "control_east": "Control E",
}


def cached(url: str, path: Path) -> Path:
    if not path.exists():
        path.write_bytes(urllib.request.urlopen(url, timeout=120).read())
    return path


def facilities():
    return json.loads((REPO / "metadata" / "facilities.geojson").read_text(encoding="utf-8"))["features"]


# ---------------------------------------------------------------- locator map
def locator(cache: Path) -> None:
    geo = json.loads(cached(NE_URL, cache / "ne_countries.geojson").read_text(encoding="utf-8"))
    fig, ax = plt.subplots(figsize=(7, 7))
    ax.set_facecolor("#DCE6EF")
    for feat in geo["features"]:
        name = feat["properties"]["ADMIN"]
        geom = feat["geometry"]
        polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
        for poly in polys:
            ax.add_patch(
                Polygon(
                    poly[0], closed=True,
                    facecolor="#E9E2D3" if name == "France" else "#F4F1EA",
                    edgecolor="#B9B2A5", linewidth=0.8,
                )
            )
    ax.scatter([SITE_LONLAT[0]], [SITE_LONLAT[1]], s=260, color=HEAT, edgecolor=PAPER, linewidth=3, zorder=5)
    ax.text(SITE_LONLAT[0] - 0.45, SITE_LONLAT[1] - 0.15, "Fos-sur-Mer", fontsize=20, fontweight="bold", color=INK, ha="right", va="top",
            path_effects=HALO_LIGHT, zorder=6)
    ax.text(2.4, 46.6, "FRANCE", fontsize=18, color=MUTED, ha="center", fontweight="bold")
    ax.text(5.6, 41.2, "Mediterranean Sea", fontsize=16, color="#4A6A88", ha="center", style="italic")
    ax.add_patch(Rectangle((REGION[0], REGION[1]), REGION[2] - REGION[0], REGION[3] - REGION[1],
                           facecolor="none", edgecolor=INK, linewidth=1.5))
    ax.set_xlim(-5.5, 10.5)
    ax.set_ylim(40.0, 51.5)
    ax.set_aspect(1 / np.cos(np.radians(45.5)))
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)
    fig.savefig(OUT / "map_locator.png", dpi=110, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)


# ---------------------------------------------------------------- regional view
def region(cache: Path) -> None:
    arr_path = cache / "region_tci.npy"
    meta_path = cache / "region_meta.json"
    if not arr_path.exists():
        with rasterio.open(TCI_URL) as src:
            tr = Transformer.from_crs(4326, src.crs, always_xy=True)
            x0, y0 = tr.transform(REGION[0], REGION[1])
            x1, y1 = tr.transform(REGION[2], REGION[3])
            win = from_bounds(x0, y0, x1, y1, src.transform)
            arr = src.read(window=win, out_shape=(3, int(win.height / 2), int(win.width / 2)))
            np.save(arr_path, arr)
            meta_path.write_text(json.dumps({"bounds": [x0, y0, x1, y1], "crs": src.crs.to_string()}))
    arr = np.load(arr_path)
    meta = json.loads(meta_path.read_text())
    x0, y0, x1, y1 = meta["bounds"]
    img = np.moveaxis(arr, 0, -1).astype(float) / 255
    img = np.clip((img - 0.02) * 1.25, 0, 1) ** 0.9

    tr = Transformer.from_crs(4326, meta["crs"], always_xy=True)
    fig, ax = plt.subplots(figsize=(11, 9))
    ax.imshow(img, extent=(x0, x1, y0, y1))
    sx0, sy0 = tr.transform(4.860, 43.424)
    sx1, sy1 = tr.transform(4.912, 43.452)
    ax.add_patch(Rectangle((sx0, sy0), sx1 - sx0, sy1 - sy0, facecolor="none", edgecolor="#FFB27A", linewidth=3))
    lx, ly = tr.transform(4.858, 43.456)
    ax.text(lx, ly, "Fos-sur-Mer steelworks", color="white", fontsize=20, fontweight="bold",
            path_effects=HALO, ha="left", va="bottom")
    for text, lon, lat in [
        ("Gulf of Fos", 4.905, 43.385),
        ("Étang de Berre", 5.07, 43.52),
        ("Grand Rhône", 4.745, 43.50),
        ("Mediterranean Sea", 4.95, 43.345),
    ]:
        x, y = tr.transform(lon, lat)
        ax.text(x, y, text, color="white", fontsize=17, style="italic", ha="center", path_effects=HALO)
    bx, by = tr.transform(4.715, 43.338)
    ax.plot([bx, bx + 5000], [by, by], color="white", linewidth=4, path_effects=HALO)
    ax.text(bx + 2500, by + 500, "5 km", color="white", fontsize=16, ha="center", path_effects=HALO)
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    ax.axis("off")
    fig.savefig(OUT / "map_region.jpg", dpi=130, bbox_inches="tight", pad_inches=0, pil_kwargs={"quality": 88}, facecolor=PAPER)
    plt.close(fig)


# ---------------------------------------------------------------- site scale
def read_scene(folder: Path, bands: list[str]):
    """Read bands resampled to the B12 grid (20 m)."""
    with rasterio.open(folder / "B12.tif") as ref:
        shape = ref.shape
        transform = ref.transform
        crs = ref.crs
    out = []
    for band in bands:
        with rasterio.open(folder / f"{band}.tif") as src:
            out.append(src.read(1, out_shape=shape, resampling=rasterio.enums.Resampling.average))
    return np.stack(out), transform, crs


def extent_of(transform, shape):
    x0, y1 = transform * (0, 0)
    x1, y0 = transform * (shape[1], shape[0])
    return (x0, x1, y0, y1)


def draw_facilities(ax, crs, keys=None, label=True, color="white", fontsize=17):
    tr = Transformer.from_crs(4326, crs, always_xy=True)
    for feat in facilities():
        key = feat["properties"]["facility"]
        if keys and key not in keys:
            continue
        lon, lat = zip(*feat["geometry"]["coordinates"][0])
        xs, ys = tr.transform(lon, lat)
        is_bf = key.startswith("bf")
        ax.add_patch(Polygon(np.c_[xs, ys], closed=True, facecolor="none",
                             edgecolor="#FFB27A" if is_bf else color, linewidth=2.2 if is_bf else 1.6,
                             linestyle="-" if not key.startswith("control") else (0, (3, 2))))
        if label:
            ax.text(max(xs) + 60, (min(ys) + max(ys)) / 2, LABELS[key], color="white", fontsize=fontsize,
                    fontweight="bold", va="center", path_effects=HALO)


def stretch(img, lo=2, hi=98):
    out = np.empty_like(img)
    for i in range(img.shape[0]):
        band = img[i]
        a, b = np.nanpercentile(band, [lo, hi])
        out[i] = np.clip((band - a) / (b - a), 0, 1)
    return np.nan_to_num(np.moveaxis(out, 0, -1))


def site_views(data: Path) -> None:
    folder = data / "20230708T103859"
    rgb, transform, crs = read_scene(folder, ["B04", "B03", "B02"])
    swir, _, _ = read_scene(folder, ["B12", "B11", "B8A"])
    ext = extent_of(transform, rgb.shape[1:])
    fig, axes = plt.subplots(1, 2, figsize=(16, 6.6))
    for ax, img, title in [
        (axes[0], stretch(rgb) ** 0.85, "Natural colour (B4, B3, B2)"),
        (axes[1], stretch(swir, 1, 99.7), "Shortwave infrared (B12, B11, B8A)"),
    ]:
        ax.imshow(img, extent=ext)
        draw_facilities(ax, crs, fontsize=15)
        ax.set_title(title, loc="left", fontsize=19, color=INK, fontweight="bold", pad=10)
        ax.axis("off")
    bx = ext[0] + 200
    by = ext[2] + 200
    axes[0].plot([bx, bx + 1000], [by, by], color="white", linewidth=4, path_effects=HALO)
    axes[0].text(bx + 500, by + 90, "1 km", color="white", fontsize=15, ha="center", path_effects=HALO)
    fig.subplots_adjust(wspace=0.04)
    fig.savefig(OUT / "map_site.jpg", dpi=120, bbox_inches="tight", pad_inches=0.02, pil_kwargs={"quality": 90}, facecolor=PAPER)
    plt.close(fig)


CHIP_DATES = [
    "20230708T103859", "20230723T103900", "20230820T104856", "20230909T104855",
    "20230926T103856", "20231006T103854", "20231115T103852", "20231218T104846",
]


def chips(data: Path) -> None:
    tr = None
    fig, axes = plt.subplots(2, len(CHIP_DATES), figsize=(17, 5.4))
    for col, stamp in enumerate(CHIP_DATES):
        folder = data / stamp
        swir, transform, crs = read_scene(folder, ["B12", "B11", "B8A"])
        if tr is None:
            tr = Transformer.from_crs(4326, crs, always_xy=True)
        img = np.nan_to_num(np.moveaxis(np.clip(swir / np.array([0.55, 0.45, 0.40])[:, None, None], 0, 1), 0, -1))
        ext = extent_of(transform, swir.shape[1:])
        for row, key in enumerate(["bf1", "bf2"]):
            ax = axes[row, col]
            feat = next(f for f in facilities() if f["properties"]["facility"] == key)
            cx, cy = tr.transform(feat["properties"]["centroid_lon"], feat["properties"]["centroid_lat"])
            ax.imshow(img, extent=ext, interpolation="nearest")
            draw_facilities(ax, crs, keys=[key], label=False)
            ax.set_xlim(cx - 190, cx + 190)
            ax.set_ylim(cy - 190, cy + 190)
            ax.set_xticks([])
            ax.set_yticks([])
            for spine in ax.spines.values():
                spine.set_color(HEAT if (key == "bf1" and stamp < "20230905") else "#C9C2B5")
                spine.set_linewidth(3 if (key == "bf1" and stamp < "20230905") else 1)
            if row == 0:
                ax.set_title(f"{stamp[6:8]} {['Jul','Aug','Sep','Oct','Nov','Dec'][int(stamp[4:6]) - 7]}",
                             fontsize=17, color=INK, pad=8)
            if col == 0:
                ax.set_ylabel(key.upper(), fontsize=19, color=INK, fontweight="bold", rotation=0, labelpad=36)
    fig.subplots_adjust(wspace=0.05, hspace=0.06)
    fig.savefig(OUT / "chips_bf.jpg", dpi=120, bbox_inches="tight", pad_inches=0.02, pil_kwargs={"quality": 90}, facecolor=PAPER)
    plt.close(fig)


def zones(data: Path) -> None:
    """Furnace extraction buffers (40 m) and local background rings (80-180 m) over SWIR."""
    from shapely.geometry import shape
    from shapely.ops import transform as shp_transform

    folder = data / "20230708T103859"
    swir, transform, crs = read_scene(folder, ["B12", "B11", "B8A"])
    img = np.nan_to_num(np.moveaxis(np.clip(swir / np.array([0.55, 0.45, 0.40])[:, None, None], 0, 1), 0, -1))
    ext = extent_of(transform, swir.shape[1:])
    tr = Transformer.from_crs(4326, crs, always_xy=True)
    fig, ax = plt.subplots(figsize=(8.5, 7))
    ax.imshow(img, extent=ext, interpolation="nearest")
    centres = []
    for feat in facilities():
        key = feat["properties"]["facility"]
        if not key.startswith("bf"):
            continue
        geom = shp_transform(lambda x, y, z=None: tr.transform(x, y), shape(feat["geometry"]))
        ring = geom.buffer(180).difference(geom.buffer(80))
        for poly in getattr(ring, "geoms", [ring]):
            ax.add_patch(Polygon(np.array(poly.exterior.coords), closed=True, facecolor="#7FB2E5", alpha=0.18,
                                 edgecolor="#9CC6F0", linewidth=1.2, linestyle=(0, (3, 2))))
        buf = geom.buffer(40)
        ax.add_patch(Polygon(np.array(buf.exterior.coords), closed=True, facecolor="none", edgecolor="#FFB27A",
                             linewidth=2.6))
        ax.add_patch(Polygon(np.array(geom.exterior.coords), closed=True, facecolor="none", edgecolor="white",
                             linewidth=1.2))
        c = geom.centroid
        centres.append((c.x, c.y))
        ax.text(c.x + 200, c.y + 20, key.upper(), color="white", fontsize=20, fontweight="bold",
                path_effects=HALO)
    mx = sum(c[0] for c in centres) / 2
    my = sum(c[1] for c in centres) / 2
    ax.set_xlim(mx - 520, mx + 520)
    ax.set_ylim(my - 430, my + 430)
    ax.plot([mx - 480, mx - 280], [my - 390, my - 390], color="white", linewidth=4, path_effects=HALO)
    ax.text(mx - 380, my - 370, "200 m", color="white", fontsize=15, ha="center", path_effects=HALO)
    ax.axis("off")
    fig.savefig(OUT / "map_zones.jpg", dpi=120, bbox_inches="tight", pad_inches=0.02, pil_kwargs={"quality": 90}, facecolor=PAPER)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--cache", type=Path, default=Path("/tmp/s2/cache"))
    args = parser.parse_args()
    args.cache.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(exist_ok=True)
    locator(args.cache)
    region(args.cache)
    site_views(args.data)
    chips(args.data)
    zones(args.data)
    print("maps written to", OUT)


if __name__ == "__main__":
    main()
