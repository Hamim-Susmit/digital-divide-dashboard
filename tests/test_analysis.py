import csv
import json
import unittest
from src.analysis import ROOT, RAW, validate, rankings, FIELDS


class AnalysisTests(unittest.TestCase):
    def setUp(self):
        with RAW.open(encoding='utf-8-sig') as f:
            self.rows = list(csv.DictReader(f))
        self.geo = json.loads((ROOT / 'data/raw/states-albers-10m.json').read_text())

    def test_snapshot(self):
        states = validate(self.rows, self.geo)
        self.assertEqual(len(states), 50)
        self.assertFalse(any('Not Enrolled' in field for field in FIELDS.values()))
        result = rankings([(s['name'], s['values'][0]) for s in states.values()])
        self.assertEqual(result[0], ('Washington', 92.96, 1, 3.59))
        self.assertEqual(result[-1], ('Mississippi', 81.89, 50, -7.48))

    def test_bad_geography(self):
        for rows in [self.rows[:-1], self.rows + self.rows[:1],
                     [dict(self.rows[0], State='Utah')] + self.rows[1:]]:
            with self.assertRaises(ValueError):
                validate(rows, self.geo)

    def test_bad_values(self):
        for value in ('', 'NaN', 'inf', '-1', '101'):
            self.rows[0]['% Households with Broadband'] = value
            with self.assertRaises(ValueError):
                validate(self.rows, self.geo)

    def test_ties(self):
        self.assertEqual(rankings([('A', 88), ('B', 88), ('C', 80)]),
                         [('A', 88, 1, 0), ('B', 88, 1, 0), ('C', 80, 3, -8)])


if __name__ == '__main__':
    unittest.main()
