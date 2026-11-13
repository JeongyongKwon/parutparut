"""반영된 좌표·지도 근거와 CSV 재입력의 일치 여부를 오프라인 검증한다."""
import csv
import json
import runpy
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

import config
from database import init_db, import_csv
from risk_rules import MAP_FIELDS


class DemoSpatialDataTests(unittest.TestCase):
    def test_coordinates_maps_and_evidence(self):
        with closing(sqlite3.connect(config.ROOT / 'data/DB_demo.db')) as connection:
            connection.row_factory = sqlite3.Row
            rows = [dict(r) for r in connection.execute('SELECT * FROM parking ORDER BY parking_id')]
            self.assertEqual(connection.execute('PRAGMA integrity_check').fetchone()[0], 'ok')
        self.assertEqual([r['parking_id'] for r in rows], [1, *range(3, 36)])
        evidence = json.loads((config.ROOT / 'data/v2_field_evidence.json').read_text(encoding='utf-8'))
        index = {(e['parking_id'], e['field']): e for e in evidence}
        to_grid = runpy.run_path(str(config.ROOT / 'api/app/core/geo.py'))['to_kma_grid']
        for row in rows:
            self.assertIsNotNone(row['latitude'])
            self.assertIsNotNone(row['longitude'])
            for field in MAP_FIELDS:
                self.assertIn(row[field], (0, 1))
                item = index[row['parking_id'], field]
                self.assertEqual(item['value'], row[field])
                if item['basis'] != 'user_assumption_no_national_river':
                    self.assertEqual((item['longitude'], item['latitude']), (row['longitude'], row['latitude']))
            if row['parking_id'] >= 23:
                self.assertEqual(to_grid(row['latitude'], row['longitude']), (row['kma_nx'], row['kma_ny']))
                for field in ('longitude', 'latitude', 'kma_nx', 'kma_ny'):
                    self.assertEqual(index[row['parking_id'], field]['value'], row[field])

    def test_csv_repeat_import_matches_db(self):
        source = config.ROOT / 'data/demo_parking.csv'
        self.assertEqual(source.read_bytes(), (config.ROOT / 'api/data/demo_parking_filled.csv').read_bytes())
        folder = config.ROOT / '.test_tmp'
        folder.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=folder) as directory:
            target = Path(directory) / 'copy.db'
            init_db(target)
            self.assertEqual(import_csv(source, target), 34)
            self.assertEqual(import_csv(source, target), 34)
            with closing(sqlite3.connect(target)) as actual, closing(sqlite3.connect(config.ROOT / 'data/DB_demo.db')) as expected:
                a = actual.execute('SELECT * FROM parking ORDER BY parking_id').fetchall()
                b = expected.execute('SELECT * FROM parking ORDER BY parking_id').fetchall()
                # JSON 문자열 공백 차이는 동일 별칭 배열로 비교한다.
                normalize = lambda rows: [(r[0], json.loads(r[1]), *r[2:]) for r in rows]
                self.assertEqual(normalize(a), normalize(b))
