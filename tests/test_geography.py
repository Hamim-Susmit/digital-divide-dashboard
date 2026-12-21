import json
import sqlite3
import unittest
from src.analysis import ROOT
from src.geography import COLUMNS


class GeographyTests(unittest.TestCase):
    def test_gis_attributes(self):
        features = json.loads((ROOT / 'site/states.geojson').read_text())['features']
        self.assertEqual(len(features), 50)
        with sqlite3.connect(f"file:{ROOT}/gis/digital-divide.gpkg?mode=ro", uri=True) as db:
            self.assertEqual(db.execute('PRAGMA integrity_check').fetchone(), ('ok',))
            self.assertEqual(db.execute("SELECT srs_id FROM gpkg_geometry_columns WHERE table_name='states'").fetchone(), (4326,))
            self.assertEqual(db.execute('SELECT COUNT(*) FROM states').fetchone(), (50,))
            self.assertEqual(db.execute('SELECT count(*) FROM layer_styles WHERE useAsDefault=1').fetchone(), (1,))
            for feature in features:
                props = feature['properties']
                self.assertEqual(feature['id'], props['fips'])
                self.assertIn(feature['geometry']['type'], ['Polygon', 'MultiPolygon'])
                fields = ('state', 'postal', *COLUMNS)
                row = db.execute(f"SELECT {','.join(fields)} FROM states WHERE fips=?",
                                 (feature['id'],)).fetchone()
                self.assertEqual(row, tuple(props[k] for k in fields))
