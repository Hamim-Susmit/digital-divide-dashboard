"""Retrieve the Census public files. No API key is required."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from urllib.request import urlopen,Request
import hashlib
import json
import time

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / '.cache'
BASE = 'https://www2.census.gov'
YEARS = [2022, 2023, 2024]
URLS = {
    f'{year}.dat': f'{BASE}/programs-surveys/acs/summary_file/{year}/table-based-SF/data/5YRData/acsdt5y{year}-b28002.dat'
    for year in YEARS
}
URLS['counties.zip'] = BASE + '/geo/tiger/GENZ2024/shp/cb_2024_us_county_5m.zip'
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
                if len(data) < 10000 or (name.endswith('.dat') and b'B28002' not in data[:1000].upper()):
                    raise ValueError(f'Unexpected source contents {url}')
                path.write_bytes(data)
                break
            except Exception as exc:
                print(name, exc, flush=True)
                if attempt == 2:
                    return None
                time.sleep(4)
    raw = path.read_bytes()
    print(name, len(raw), raw[:120] if name.endswith('.dat') else raw[:4], flush=True)
    return {'file': name, 'url': url, 'sha256': hashlib.sha256(raw).hexdigest()}


if __name__ == '__main__':
    import openpyxl
    CACHE.mkdir(exist_ok=True)
    with ThreadPoolExecutor(3) as pool:
        manifest = list(pool.map(fetch, URLS.items()))
    (CACHE / 'sources.json').write_text(json.dumps(manifest, indent=2))
    sheet = openpyxl.load_workbook(CACHE / 'urban.xlsx', read_only=True, data_only=True).active
    for row in sheet.iter_rows(max_row=7, values_only=True):
        print(str(row)[:600])
    for year in YEARS:
        if not (CACHE / f"{year}.dat").exists(): continue
        for line in (CACHE / f'{year}.dat').read_text(encoding='latin1').splitlines():
            if '0500000US01001' in line:
                print(year, line[:250])
                break
