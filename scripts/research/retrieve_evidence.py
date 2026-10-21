"""Cache public source documents and record access results, without credentials.

This optional research command is separate from the offline analysis CLI.
It never submits registration forms or retrieves restricted polygon datasets.
"""

import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
SOURCES = [
    (
        "R01",
        "SEC 2023 filing",
        "https://www.sec.gov/Archives/edgar/data/1243429/000124342924000005/mt-20231231.htm",
    ),
    (
        "R02",
        "SEC 2024 filing",
        "https://www.sec.gov/Archives/edgar/data/1243429/000124342925000017/mt-20241231.htm",
    ),
    (
        "R03",
        "Company industrial dossier 2025",
        "https://france.arcelormittal.com/IMG/pdf/debatfbp-arcelormittal-dmo.pdf",
    ),
    (
        "R04",
        "2023 fact book alternate host",
        "https://annualreview2023.arcelormittal.com/media/shgb4sw5/arcelor-mittal-fact-book-2023.pdf",
    ),
    (
        "R05",
        "GEM Fos asset page",
        "https://www.gem.wiki/ArcelorMittal_M%C3%A9diterran%C3%A9e_-_Fos_sur_Mer_steel_plant",
    ),
    ("R06", "GEM tracker", "https://globalenergymonitor.org/projects/global-iron-steel-tracker"),
    (
        "R07",
        "TransitionZero 2021 whitepaper",
        "https://blog.transitionzero.org/hubfs/Analysis/The%2BSpotlight%2BEffect.pdf",
    ),
    (
        "R08",
        "TransitionZero methodology",
        "https://www.transitionzero.org/insights/steel-data-explainer",
    ),
    (
        "R09",
        "TransitionZero registration",
        "https://www.transitionzero.org/products/steel-asset-polygons-download-form",
    ),
    (
        "R10",
        "TransitionZero terms",
        "https://www.transitionzero.org/terms/steel-asset-polygons-terms",
    ),
    (
        "R11",
        "Copernicus baseline documentation",
        "https://documentation.dataspace.copernicus.eu/Data/Others/Sentinel2_L2A_baseline.html",
    ),
    (
        "R12",
        "ESA April 2023 quality report",
        "https://sentinels.copernicus.eu/documents/d/sentinel/ompc-cs-dqr-002-03-2023-i60r0-msi-l2a-dqr-april-2023",
    ),
    (
        "R13",
        "USGS band specification",
        "https://www.usgs.gov/faqs/what-are-band-designations-landsat-satellites",
    ),
    ("R14", "Copernicus API documentation", "https://documentation.dataspace.copernicus.eu/"),
    (
        "R15",
        "IREP portal",
        "https://www.georisques.gouv.fr/donnees/bases-de-donnees/installations-industrielles-rejetant-des-polluants",
    ),
    (
        "R16",
        "Company 2023 fact book",
        "https://corporate.arcelormittal.com/media/zsmpkwx2/arcelormittal-factbook-2023-web_interactive_april-30th.pdf",
    ),
    (
        "R17",
        "Company 2022 fact book",
        "https://corporate.arcelormittal.com/media/pfwpkrrw/arcelor-mittal-fact-book-2022.pdf",
    ),
    (
        "R18",
        "Company 2021 fact book",
        "https://corporate.arcelormittal.com/media/3z1ozw5h/arcelor-mittal-fact-book-2021.pdf",
    ),
    (
        "R19",
        "Company 2020 fact book",
        "https://corporate-media.arcelormittal.com/media/kl3iewkk/fact-book-2020.pdf",
    ),
    (
        "R20",
        "Company 2024 retrospective",
        "https://corporate.arcelormittal.com/media/uxalzwal/annual-report-2024-of-arcelormittal-parent-company.pdf",
    ),
    (
        "R21",
        "Company Q3 2023 results",
        "https://corporate.arcelormittal.com/media/news/regulatory-news/arcelormittal-reports-third-quarter-2023-results",
    ),
    (
        "R22",
        "Company 2023 full year results",
        "https://corporate.arcelormittal.com/media/news/regulatory-news/arcelormittal-reports-fourth-quarter-and-full-year-2023-results",
    ),
    (
        "R23",
        "Company 2020 fact book CDN",
        "https://cdn.arcelormittal.com/media/vgcelxk3/fact-book-2020.pdf",
    ),
    (
        "R24",
        "Company 2019 fact book",
        "https://corporate-media.arcelormittal.com/media/mctdt4lr/factbook2019-no-sd-no-quotes-may-optimize.pdf",
    ),
    (
        "R25",
        "Company 2023 fact book CDN",
        "https://cdn.arcelormittal.com/media/zsmpkwx2/arcelormittal-factbook-2023-web_interactive_april-30th.pdf",
    ),
    (
        "R26",
        "Company 2022 fact book CDN",
        "https://cdn.arcelormittal.com/media/pfwpkrrw/arcelor-mittal-fact-book-2022.pdf",
    ),
    (
        "R27",
        "Company 2021 fact book CDN",
        "https://cdn.arcelormittal.com/media/3z1ozw5h/arcelor-mittal-fact-book-2021.pdf",
    ),
    (
        "R28",
        "Company 2024 report CDN",
        "https://cdn.arcelormittal.com/media/uxalzwal/annual-report-2024-of-arcelormittal-parent-company.pdf",
    ),
]


def retrieve(entry):
    source_id, title, url = entry
    record = {
        "source_id": source_id,
        "title": title,
        "url": url,
        "accessed_utc": datetime.now(timezone.utc).isoformat(),
    }
    cache = ROOT / "references" / "cache"
    cache.mkdir(parents=True, exist_ok=True)
    try:
        request = urllib.request.Request(
            url, headers={"User-Agent": "Scientific feasibility study contact not provided"}
        )
        with urllib.request.urlopen(request, timeout=35) as response:
            data = response.read()
            mime = response.headers.get("Content-Type", "")
        suffix = ".pdf" if data.startswith(b"%PDF") else ".html"
        path = cache / (source_id + suffix)
        path.write_bytes(data)
        record.update(
            status="retrieved",
            bytes=len(data),
            sha256=sha256(data).hexdigest(),
            cache_file=str(path.relative_to(ROOT)),
            mime=mime,
        )
    except Exception as exc:
        record.update(status="unavailable", access_error=str(exc), bytes=0)
    return record


def main():
    import sys

    selected = [s for s in SOURCES if not sys.argv[1:] or s[0] in sys.argv[1:]]
    with ThreadPoolExecutor(max_workers=5) as pool:
        records = list(pool.map(retrieve, selected))
    target = ROOT / "metadata" / "source_access.csv"
    frame = pd.DataFrame(records)
    if target.exists():
        old = pd.read_csv(target)
        frame = pd.concat([old[~old.source_id.isin(frame.source_id)], frame], ignore_index=True)
    frame.sort_values("source_id").to_csv(target, index=False)
    for r in records:
        print(r["source_id"], r["status"], r.get("bytes", 0), r.get("access_error", ""))


if __name__ == "__main__":
    main()
