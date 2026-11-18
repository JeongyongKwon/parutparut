"""혼합시설 우선순위와 구형 DB 이관, 미확인 capacity 회귀 검증."""
import csv
import json
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
import config
from database import init_db, import_csv, FIELDS
from migrate_v4 import migrate
from risk_rules import collapse_facility_types


class FacilityContractTests(unittest.TestCase):
    def test_mixed_facility_priority(self):
        self.assertEqual(collapse_facility_types(['underground','parking_building','outdoor_open']), 'underground')
        self.assertEqual(collapse_facility_types(['underground','unknown']), 'underground')
        self.assertEqual(collapse_facility_types(['parking_building','outdoor_open']), 'outdoor_open')
        self.assertEqual(collapse_facility_types(['outdoor_covered','outdoor_open']), 'outdoor_open')
        self.assertEqual(collapse_facility_types(['parking_building','outdoor_covered']), 'outdoor_covered')
        self.assertEqual(collapse_facility_types(['parking_building','unknown']), 'unknown')
        self.assertEqual(collapse_facility_types([]), 'unknown')
        with self.assertRaises(ValueError): collapse_facility_types(['mixed'])

    def test_legacy_schema_migration_preserves_other_fields(self):
        folder=config.ROOT/'.test_tmp';folder.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=folder) as tmp:
            db=Path(tmp)/'legacy.db'
            schema=(config.ROOT/'schema.sql').read_text(encoding='utf-8')
            schema=schema.replace('    kma_nx INTEGER', "    roof_type TEXT,\n    kma_nx INTEGER")
            schema=schema.replace("'outdoor_covered','unknown'", "'outdoor_covered','mixed','building_attached','unknown'")
            with closing(sqlite3.connect(db)) as c,c:
                c.executescript(schema)
                c.execute("INSERT INTO parking(parking_id,name,roof_type,facility_type,capacity,urban_flood_30y) VALUES(1,'mixed lot','mixed','mixed',81,1)")
                c.execute("INSERT INTO parking(parking_id,name,facility_type) VALUES(3,'parking tower','parking_tower')")
                c.execute("INSERT INTO parking(parking_id,name,roof_type,facility_type) VALUES(2,'unconfirmed','ground','building_attached')")
                c.execute('CREATE INDEX parking_name_idx ON parking(name)')
            self.assertTrue(migrate(db, backup_dir=Path(tmp)/'backups').exists())
            self.assertIsNone(migrate(db, backup_dir=Path(tmp)/'backups'))
            with closing(sqlite3.connect(db)) as c:
                self.assertEqual(c.execute('SELECT capacity,urban_flood_30y,facility_type FROM parking WHERE parking_id=1').fetchone(),(81,1,'underground'))
                self.assertEqual(c.execute('SELECT facility_type FROM parking WHERE parking_id=2').fetchone()[0],'unknown')
                self.assertNotIn('roof_type',[r[1] for r in c.execute('PRAGMA table_info(parking)')])
                self.assertEqual(c.execute('SELECT facility_type FROM parking WHERE parking_id=3').fetchone(),
                                 ('parking_tower',))
                self.assertTrue(c.execute("SELECT 1 FROM sqlite_master WHERE name='parking_name_idx'").fetchone())
                with self.assertRaises(sqlite3.IntegrityError): c.execute("UPDATE parking SET facility_type='mixed'")

    def test_unknown_capacity_import(self):
        folder=config.ROOT/'.test_tmp';folder.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=folder) as tmp:
            db=Path(tmp)/'test.db';init_db(db)
            row=dict.fromkeys(FIELDS,'');row.update(parking_id='99',kakao_ids='[]',name='unknown capacity',capacity='unknown',facility_type='unknown')
            p=Path(tmp)/'input.csv'
            with p.open('w',encoding='utf-8',newline='') as f:
                w=csv.DictWriter(f,fieldnames=FIELDS);w.writeheader();w.writerow(row)
            import_csv(p,db)
            with closing(sqlite3.connect(db)) as c:
                self.assertEqual(c.execute('SELECT capacity,facility_type FROM parking').fetchone(),(None,'unknown'))

    def test_review_evidence_matches_database(self):
        review=json.loads((config.ROOT/'data/facility_capacity_review.json').read_text(encoding='utf-8'))
        with closing(sqlite3.connect(config.DB_demo)) as c:
            expected = {pid: (name, address, capacity, facility_type) for pid, name, address, capacity, facility_type
                        in c.execute('SELECT parking_id,name,address,capacity,facility_type FROM parking')}
            self.assertCountEqual([entry['parking_id'] for entry in review['parkings']], expected)
            for entry in review['parkings']:
                self.assertEqual(expected[entry['parking_id']],
                                 (entry['name'], entry['address'], entry['capacity'], entry['facility_type']))
                if entry['capacity'] is not None: self.assertTrue(entry['capacity_sources'])
                if entry['facility_type']!='unknown': self.assertTrue(entry['facility_sources'])
