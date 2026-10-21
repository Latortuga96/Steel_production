"""Download public reference documents; analysis itself runs offline."""
from pathlib import Path
import requests

root = Path('references')
root.mkdir(exist_ok=True)
sources = {
    'osm_bf1.json': 'https://www.openstreetmap.org/api/0.6/way/104514180/full.json',
    'osm_bf2.json': 'https://www.openstreetmap.org/api/0.6/way/104513374/full.json',
    'annual_report_2023.pdf': 'https://cdn.financialreports.eu/financialreports/media/filings/2267/2024/10-K/2267_10-k_2024-03-27_6b7bea0c-a2e9-4564-8bb6-e4f751ceef12.pdf',
}
for name, url in sources.items():
    if (root/name).exists():
        print(name,'already present; preserving the cached source',flush=True)
        continue
    try:
        r = requests.get(url, timeout=50, headers={'User-Agent':'FosSteelTechnicalStudy/1.0'})
        r.raise_for_status()
        (root/name).write_bytes(r.content)
        print(name,r.status_code,len(r.content),flush=True)
    except requests.RequestException as exc:
        print(name, str(exc),flush=True)
