import csv
import json
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class BusinessIntelligenceTests(unittest.TestCase):
    def test_report_bindings(self):
        with zipfile.ZipFile(ROOT/'powerbi/Broadband.zip') as archive:
            model=json.loads(archive.read('Broadband.SemanticModel/model.bim'))['model']
            refs=set()
            for t in model['tables']:
                file='panel.csv' if t['name']=='Survey' else 'counties.csv'
                with (ROOT/'site/atlas/data'/file).open() as stream:
                    headers=next(csv.reader(stream))
                for col in t['columns']:
                    self.assertIn(col['sourceColumn'],headers)
                for item in t['columns']+t['measures']:
                    refs.add(t['name']+'.'+item['name'])
            pages=[p for p in archive.namelist() if p.endswith('/page.json')]
            self.assertEqual(len(pages),4)
            for name in archive.namelist():
                if name.endswith('/visual.json'):
                    query=json.loads(archive.read(name))['visual']['query']['queryState']
                    for role in query.values():
                        for field in role['projections']:
                            self.assertIn(field['queryRef'],refs)
