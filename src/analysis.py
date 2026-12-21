"""Rebuild the dashboard and analyst exports using Python 3.10+."""
import csv
import json
import math
import sqlite3
import statistics as stats
from pathlib import Path
from src.preview import preview
from src.geography import export

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / 'data/raw/states.csv'
CODES = 'AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY'.split()
FIPS = '01 02 04 05 06 08 09 10 12 13 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 33 34 35 36 37 38 39 40 41 42 44 45 46 47 48 49 50 51 53 54 55 56'.split()
FIELDS = {
    'Broadband households': '% Households with Broadband',
    'Median household income': 'Median Household Income',
    'Below poverty line': '% Below Poverty Line',
    'Bachelor’s degree or higher': "% With Bachelor's or Higher",
    'Smartphone-only households': '% Smartphone-Only Households',
    'Households without a computer': '% Households Without Computer',
    'Internet use at home': '% Households Using Internet at Home',
    'Without high school diploma': '% Without High School Diploma',
    'Ages 5–17 without internet': '% School-Age (5–17) No Internet',
    'Unemployment': 'Unemployment Rate (%)',
    'Public assistance': '% With Public Assistance',
}


def validate(records, topology):
    names = {g['id']: g['properties']['name'] for g in topology['objects']['states']['geometries']}
    expected = dict(zip(CODES, FIPS))
    result = {}
    for row in records:
        code = row['state_id']
        fips = expected.pop(code, None)
        if not fips or row['Geo_ID'] != '0400000US' + fips or names[fips] != row['State']:
            raise ValueError(f'Unknown, duplicate or mismatched state {code}')
        values = []
        for field in FIELDS.values():
            value = float(row[field])
            limit = math.inf if field == 'Median Household Income' else 100
            if not math.isfinite(value) or not 0 <= value <= limit:
                raise ValueError(f'Invalid {field} for {code}')
            values.append(value)
        result[fips] = dict(name=row['State'], code=code, values=values)
    if expected:
        raise ValueError(f'Missing states {sorted(expected)}')
    return result


def rankings(rows):
    db = sqlite3.connect(':memory:')
    try:
        db.execute('CREATE TABLE access(state TEXT PRIMARY KEY, broadband REAL)')
        db.executemany('INSERT INTO access VALUES (?, ?)', rows)
        return db.execute((ROOT / 'sql/rankings.sql').read_text()).fetchall()
    finally:
        db.close()


def build():
    (ROOT / 'site').mkdir(exist_ok=True)
    topology = json.loads((ROOT / 'data/raw/states-albers-10m.json').read_text())
    with RAW.open(encoding='utf-8-sig') as f:
        data = validate(csv.DictReader(f), topology)
    rows = list(data.values())
    results = rankings([(r['name'], r['values'][0]) for r in rows])
    with (ROOT / 'site/rankings.csv').open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['state', 'broadband_pct', 'rank_desc', 'gap_from_median_pp'])
        writer.writerows(results)
    columns = list(zip(*(r['values'] for r in rows)))
    figure = preview(results, stats.median(columns[0]))
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs/broadband.svg").write_text(figure, encoding="utf-8")
    print(results[0], results[-1], stats.median(columns[0]))
    for label, col in zip(list(FIELDS)[1:4], columns[1:4]):
        print(label, round(stats.correlation(columns[0], col), 3))
    payload = json.dumps(dict(labels=list(FIELDS), data=data, topology=topology, layer=export(ROOT, data)),
                         separators=(',', ':')).replace('<', r'\u003c')
    template = (ROOT / 'src/template.html').read_text(encoding='utf-8')
    (ROOT / 'site/states.html').write_text(template.replace('/*DATA*/', payload), encoding='utf-8')


if __name__ == '__main__':
    build()
