import csv
import json
from pathlib import Path
import unittest

D = Path(__file__).resolve().parents[1]/'site/atlas/data'


class CountyTests(unittest.TestCase):
    def test_coverage(self):
        with (D/'panel.csv').open() as f:
            panel = list(csv.DictReader(f))
        codes = {r['fips'] for r in panel}
        self.assertEqual(len(codes),3144)
        self.assertEqual(len(panel),9432)
        self.assertEqual(len({(r['fips'],r['year']) for r in panel}),9432)
        geometry = json.loads((D/'boundaries.geojson').read_text())
        self.assertEqual({g['properties']['GEOID'] for g in geometry['features']},codes)
        for row in panel:
            self.assertEqual(int(row['households'])-int(row['subscribers']),int(row['gap']))
            self.assertGreaterEqual(float(row['moe']),0)
            self.assertAlmostEqual(float(row['rate']),100*int(row['subscribers'])/int(row['households']),places=4)

    def test_decisions(self):
        with (D/'counties.csv').open() as f:
            rows = list(csv.DictReader(f))
        report=json.loads((D/'summary.json').read_text())
        self.assertEqual(len(rows),3144)
        self.assertEqual(sum(int(r['gap']) for r in rows),11654423)
        self.assertEqual(sum(r['group']=='Unclassified' for r in rows),9)
        self.assertEqual(sum(r['cluster']=='Untested' for r in rows),6)
        for field, scenario in report['scenarios'].items():
            chosen=sorted([r for r in rows if r['reliable_screen']=='True'],key=lambda r:-float(r[field]))[:50]
            self.assertEqual(sum(int(r['gap']) for r in chosen),scenario['gap'])
            self.assertTrue(all(float(r['moe']) <= 5 for r in chosen))
        self.assertEqual(report['regression']['n'],3134)
        self.assertAlmostEqual(report['spatial']['moran'],.4638)
