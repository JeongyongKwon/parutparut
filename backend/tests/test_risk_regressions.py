"""폐기 필드 이관·시간대별 지도 OR·미확인 하천 처리 회귀 검증."""
import json
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
import config
from database import init_db, import_csv, FIELDS
from evaluate_risk import evaluate_risk
from migrate_v4 import migrate
from risk_rules import MAP_FIELDS, HOURLY_THRESHOLDS, CUMULATIVE_THRESHOLDS


class CurrentRulesTests(unittest.TestCase):
    def test_non_nested_maps_across_times(self):
        parking=dict(near_river=0,**dict.fromkeys(MAP_FIELDS,0))
        parking['urban_flood_30y']=1
        w=dict(current_mm_h=60,forecast_mm_h=[75,0,0,None,None,None],warning_level='none')
        result=evaluate_risk(parking,w)
        self.assertTrue(result['excluded'])
        self.assertEqual(result['scenario_years'],50)
        self.assertEqual(result['reason_codes'],['urban_flood_map'])
        parking['urban_flood_30y']=None
        self.assertIn('flood_map_unavailable',evaluate_risk(parking,w)['reason_codes'])

    def test_unconfirmed_and_warning(self):
        w=dict(current_mm_h=0,forecast_mm_h=[0]*6,warning_level='advisory')
        self.assertEqual(evaluate_risk({'near_river':None},w)['reason_code'],'near_river_unavailable')
        self.assertEqual(evaluate_risk({'near_river':1},w)['reason_code'],'river_adjacent_warning')
        self.assertFalse(evaluate_risk({'near_river':0},w)['excluded'])
        self.assertEqual(HOURLY_THRESHOLDS,(60,75,90,105,120,135))
        self.assertEqual(CUMULATIVE_THRESHOLDS,(240,260,280,310,340,370))

    def test_migration_preserves_rows_and_constraints(self):
        folder=config.ROOT/'.test_tmp';folder.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=folder) as tmp:
            db=Path(tmp)/'old.db'
            init_db(db);import_csv(config.ROOT/'data/demo_parking.csv',db)
            with closing(sqlite3.connect(db)) as c,c:
                c.execute('ALTER TABLE parking ADD COLUMN flood_depth_30y_m REAL')
                c.execute('UPDATE parking SET flood_depth_30y_m=.4')
                c.execute('CREATE INDEX parking_name_idx ON parking(name)')
                before=c.execute('SELECT '+','.join(FIELDS)+' FROM parking ORDER BY parking_id').fetchall()
            backup=migrate(db, backup_dir=Path(tmp)/'backups')
            self.assertTrue(backup.exists())
            self.assertIsNone(migrate(db, backup_dir=Path(tmp)/'backups'))
            with closing(sqlite3.connect(db)) as c:
                self.assertEqual([r[1] for r in c.execute('PRAGMA table_info(parking)')],FIELDS)
                self.assertEqual(before,c.execute('SELECT * FROM parking ORDER BY parking_id').fetchall())
                self.assertTrue(c.execute("SELECT 1 FROM sqlite_master WHERE name='parking_name_idx'").fetchone())
                with self.assertRaises(sqlite3.IntegrityError):c.execute("UPDATE parking SET facility_type='invalid'")

    def test_data_evidence_and_no_depth_columns(self):
        evidence=json.loads((config.ROOT/'data/v2_field_evidence.json').read_text(encoding='utf-8'))
        index={(e['parking_id'],e['field']):e for e in evidence}
        with closing(sqlite3.connect(config.ROOT/'data/DB_demo.db')) as c:
            self.assertFalse(any(r[1].startswith('flood_depth_') for r in c.execute('PRAGMA table_info(parking)')))
            for pid,near,facility in c.execute('SELECT parking_id,near_river,facility_type FROM parking'):
                self.assertEqual(index[pid,'near_river']['value'],near)
                self.assertEqual(index[pid,'facility_type']['value'],facility)
                self.assertNotEqual(index[pid,'near_river']['basis'],'synthetic_demo')
