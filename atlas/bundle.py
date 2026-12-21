"""Package only the fields used by the offline map; GIS downloads retain all fields."""
import csv
import gzip
import base64
import json
from pathlib import Path

D = Path(__file__).resolve().parents[1] / 'site/atlas/data'


def bundle():
    with (D / 'counties.csv').open() as f:
        counties = {r['fips']:r for r in csv.DictReader(f)}
    with (D / 'panel.csv').open() as f:
        for row in csv.DictReader(f):
            counties[row['fips']][row['year']] = {k:row[k] for k in
                ['rate','moe','gap','households','subscribers','cell_pct','offline_pct']}
    geo = json.loads((D / 'boundaries.geojson').read_text())
    assert len(geo['features']) == len(counties) == 3144
    for feature in geo['features']:
        feature['properties'] = counties.pop(feature['properties']['GEOID'])
    assert not counties
    raw = json.dumps(geo,separators=(',',':')).encode()
    payload = base64.b64encode(gzip.compress(raw,compresslevel=6,mtime=0)).decode()
    (D / 'map.js').write_text("const encodedMap = '"+payload+"';\n")


if __name__ == '__main__':
    bundle()
