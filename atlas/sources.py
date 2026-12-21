"""Retrieve the Census public files. No API key is required."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from urllib.request import urlopen,Request
import hashlib
import json
import time
import os

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / ".cache" / os.environ.get("ACS_END", "2024")
BASE = 'https://www2.census.gov'
END = int(os.environ.get("ACS_END", "2024"))
YEARS = list(range(END - 2, END + 1))
URLS = {
    f'{year}.dat': f'{BASE}/programs-surveys/acs/summary_file/{year}/table-based-SF/data/5YRData/acsdt5y{year}-b28002.dat'
    for year in YEARS
}
URLS['counties.zip'] = BASE + f'/geo/tiger/GENZ{END}/shp/cb_{END}_us_county_5m.zip'
URLS['urban.xlsx'] = BASE + '/geo/docs/reference/ua/2020_UA_COUNTY.xlsx'


def fetch(item):
    name, url = item
    path = CACHE / name
    if not path.exists():
        for attempt in range(3):
            try:
                req = Request(url, headers={'User-Agent': 'DigitalDivideDashboard/1.0 (github.com/Hamim-Susmit/digital-divide-dashboard)'})
                with urlopen(req, timeout=90) as response:
                    data = response.read()
                if len(data) < 10000 or (name.endswith('.dat') and b"_E001" not in data[:1000].upper()):
                    raise ValueError(f'Unexpected source contents {url}')
                path.write_bytes(data)
                break
            except Exception as exc:
                print(name, exc, flush=True)
                if attempt == 2:
                    raise
                time.sleep(4)
    raw = path.read_bytes()
    print(name, len(raw), raw[:120] if name.endswith('.dat') else raw[:4], flush=True)
    return {'file': name, 'url': url, 'sha256': hashlib.sha256(raw).hexdigest()}


for table in ['b28001','b19013','b17001','b15003','b28004']:
    URLS[table+'.dat'] = URLS[f'{END}.dat'].replace('b28002', table)


def download():
    CACHE.mkdir(exist_ok=True, parents=True)
    with ThreadPoolExecutor(3) as pool:
        manifest = list(pool.map(fetch, URLS.items()))
    (CACHE / 'sources.json').write_text(json.dumps(manifest, indent=2))


if __name__ == '__main__':
    download()
