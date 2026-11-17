"""반영된 좌표·지도 근거와 CSV 재입력의 일치 여부를 오프라인 검증한다."""
import json
import runpy
import sqlite3
import tempfile
import unittest
from collections import Counter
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
        self.assertEqual([r['parking_id'] for r in rows], list(range(1, len(rows) + 1)))
        self.assertEqual({r['address'].split()[2] for r in rows}, {'팔달구', '권선구', '영통구', '장안구'})
        self.assertTrue(all(json.loads(r['kakao_ids']) for r in rows))
        evidence = json.loads((config.ROOT / 'data/v2_field_evidence.json').read_text(encoding='utf-8'))
        manifest = json.loads((config.ROOT / 'data/map_manifest.json').read_text(encoding='utf-8'))
        self.assertEqual(manifest['summary'], Counter(e['basis'] for e in evidence if e['field'] in MAP_FIELDS))
        index = {(e['parking_id'], e['field']): e for e in evidence}
        self.assertEqual(len(index), len(evidence))
        self.assertEqual({pid for pid, _ in index}, {r['parking_id'] for r in rows})
        to_grid = runpy.run_path(str(config.ROOT / 'api/app/core/geo.py'))['to_kma_grid']
        for row in rows:
            dong = index[row["parking_id"], "administrative_dong"]["value"]
            self.assertNotIn(dong, {"영통1동", "영통3동", "망포1동"})
            if row["address"].split()[2] == "장안구":
                self.assertTrue(all(row[field] == 0 for field in MAP_FIELDS if field.startswith("national_river_")))
            for field in MAP_FIELDS:
                self.assertIn(row[field], (0, 1))
                item = index[row['parking_id'], field]
                self.assertEqual(item['value'], row[field])
                if item['basis'] != 'user_assumption_no_national_river':
                    self.assertEqual((item['longitude'], item['latitude']), (row['longitude'], row['latitude']))
            self.assertEqual(to_grid(row['latitude'], row['longitude']), (row['kma_nx'], row['kma_ny']))


    def test_csv_repeat_import_matches_db(self):
        source = config.ROOT / 'data/demo_parking.csv'
        folder = config.ROOT / '.test_tmp'
        folder.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=folder) as directory:
            target = Path(directory) / 'copy.db'
            init_db(target)
            imported = import_csv(source, target)
            self.assertEqual(import_csv(source, target), imported)
            with closing(sqlite3.connect(target)) as actual, closing(sqlite3.connect(config.ROOT / 'data/DB_demo.db')) as expected:
                a = actual.execute('SELECT * FROM parking ORDER BY parking_id').fetchall()
                b = expected.execute('SELECT * FROM parking ORDER BY parking_id').fetchall()
                # JSON 문자열 공백 차이는 동일 별칭 배열로 비교한다.
                normalize = lambda rows: [(r[0], json.loads(r[1]), *r[2:]) for r in rows]
                self.assertEqual(normalize(a), normalize(b))
