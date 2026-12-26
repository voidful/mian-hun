import csv
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from scripts.import_kml import review_rows
from scripts.search_shops import find, wait_minutes
from scripts.sync_data import DB, DATA, generated, spreadsheet, validate


class DirectoryTests(unittest.TestCase):
    def setUp(self):
        self.db = json.loads(DB.read_text(encoding='utf-8'))
        self.rows = self.db['shops']

    def test_files_are_reproducible(self):
        files = generated()
        for path, value in files.items():
            self.assertEqual(path.read_bytes(), value.encode(), path.name)
        self.assertEqual(json.loads(files[DATA / 'ramen-database-min.json']), self.db)
        records = list(csv.DictReader(io.StringIO(files[DATA / 'ramen-shops.csv'])))
        self.assertEqual([s['id'] for s in records], [s['id'] for s in self.rows])
        js = files[DATA / 'shop-data.js']
        index = json.loads(js.removeprefix('const S = ').removesuffix(';\n'))
        self.assertEqual([(s['id'], s['n'], s['status']) for s in index],
                         [(s['id'], s['name'], s['status']) for s in self.rows])

    def test_no_duplicate_branches_in_results(self):
        candidates = list(find(self.rows))
        self.assertEqual(len(candidates), self.db['meta']['candidates'])
        self.assertEqual(len(list(find(self.rows, query='墨洋'))), 1)
        self.assertEqual(len(list(find(self.rows, query='墨洋', include_history=True))), 2)
        self.assertFalse(list(find(self.rows, query='麵屋一燈')))
        self.assertFalse(list(find(self.rows, query='一蘭 桃園')))

    def test_multi_term_and_price(self):
        a = list(find(self.rows, query='臺北 大安 醬油'))
        b = list(find(self.rows, city='台北市', district='大安區', broth='醬油'))
        self.assertEqual(a, b)
        self.assertTrue(list(find(a, query='大角', max_price=340)))
        self.assertFalse(list(find(a, query='大角', max_price=339)))
        self.assertFalse(list(find(a, query='大角', max_wait=60)))

    def test_exact_wait_minutes(self):
        self.assertEqual([wait_minutes(t) for t in ('免排隊', '5分', '15分', '25分', '45分', '開門即滿')],
                         [0, 5, 15, 25, 45, None])
        for s in find(self.rows, max_wait=15):
            self.assertLessEqual(wait_minutes(s['wait_time']), 15)

    def test_unusual_names(self):
        self.assertEqual(len(list(find(self.rows, query="Hiro's 北區"))), 1)
        name = '含 "引號", 逗號\n換行'
        text = spreadsheet([{'name': name}])
        self.assertEqual(next(csv.DictReader(io.StringIO(text)))['name'], name)

    def test_invalid_index(self):
        self.rows[0]['id'] = self.rows[1]['id']
        with self.assertRaises(ValueError):
            validate(self.db)

    def test_invalid_source(self):
        row = next(x for x in self.rows if x.get('source_url'))
        row['source_url'] = 'file:///not-a-web-source'
        with self.assertRaises(ValueError):
            validate(self.db)

    def test_kml_requires_review(self):
        mark = '<Placemark><name>大角拉麵</name><Point><coordinates>121.5,25,0</coordinates></Point></Placemark>'
        with TemporaryDirectory() as folder:
            path = Path(folder) / 'map.kml'
            path.write_text('<kml xmlns="http://www.opengis.net/kml/2.2">' + mark*2 + '</kml>', encoding='utf-8')
            rows = list(review_rows(path, self.db))
            self.assertEqual(len(rows), 1)
            self.assertTrue(rows[0]['same_name_in_database'])
            self.assertEqual(rows[0]['status'], 'needs_review')
