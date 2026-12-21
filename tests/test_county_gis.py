import csv
import json
from pathlib import Path
import sqlite3
import unittest
import gzip
import base64

ROOT = Path(__file__).resolve().parents[1]
D = ROOT/'site/atlas/data'


class MapTests(unittest.TestCase):
    def test_layers_match(self):
        payload=(D/'map.js').read_text().split("'")[1]
        geo=json.loads(gzip.decompress(base64.b64decode(payload)))
        with (D/'counties.csv').open() as stream:
            rows={r['fips']:r for r in csv.DictReader(stream)}
        with sqlite3.connect(f"file:{ROOT}/gis/counties.gpkg?mode=ro", uri=True) as db:
            self.assertEqual(db.execute('pragma integrity_check').fetchone(), ('ok',))
            self.assertEqual(db.execute('select srs_id from gpkg_geometry_columns').fetchone(),(4326,))
            self.assertEqual(db.execute('select count(*) from layer_styles where useAsDefault=1').fetchone(),(1,))
            stored={fips:(rate,gap,cluster) for fips,rate,gap,cluster in db.execute('select fips,rate,gap,cluster from counties')}
        for feature in geo['features']:
            p=feature['properties']
            r=rows.pop(p['fips'])
            self.assertAlmostEqual(float(p['2024']['rate']),float(r['rate']),places=4)
            self.assertEqual(stored.pop(p['fips']),(float(r['rate']),float(r['gap']),r['cluster']))
        self.assertFalse(rows or stored)
