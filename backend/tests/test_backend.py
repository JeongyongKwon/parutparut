"""v2 지도/특보 필터와 DB·점수의 오프라인 회귀 테스트."""
import csv,json,sqlite3,tempfile,unittest
from pathlib import Path
from contextlib import closing
import config
from database import init_db,import_csv,get_parking_details,find_parking,FIELDS
from evaluate_risk import evaluate_risk,select_scenario
from risk_rules import MAP_FIELDS,NEW_COLUMNS,YEARS,HOURLY_THRESHOLDS,CUMULATIVE_THRESHOLDS
from score_candidates import score_candidates,calculate_score,ranking_key
from migrate_v2 import migrate


def weather(current=0,forecast=None,warning='none'):
    return dict(current_mm_h=current,forecast_mm_h=[0]*6 if forecast is None else forecast,warning_level=warning)

def parking(**kwargs):return dict(near_river=0,**dict.fromkeys(MAP_FIELDS,0),**kwargs)

class RiskTests(unittest.TestCase):
    def test_boundaries(self):
        for cumulative,thresholds in [(False,HOURLY_THRESHOLDS),(True,CUMULATIVE_THRESHOLDS)]:
            for i,(t,y) in enumerate(zip(thresholds,YEARS)):
                self.assertEqual(select_scenario(t,cumulative),y)
                self.assertEqual(select_scenario(t-.001,cumulative),YEARS[i-1] if i else None)
            self.assertEqual(select_scenario(10000,cumulative),500)
    def test_three_hours_and_cumulative(self):
        r=evaluate_risk(parking(),weather(0,[115,115,115,None,999,999]))
        self.assertEqual(r['scenario_years'],200)
        self.assertEqual(len(r['timeline']),4)
        self.assertEqual(r['maps']['urban']['scenario_years'],100)
        r=evaluate_risk(parking(),weather(135,[0]*6))
        self.assertEqual(r['timeline'][-1]['cumulative_mm'],0)
        self.assertEqual(r['scenario_years'],500)
    def test_mapping(self):
        for rain,expected in [(60,[30,None,None]),(90,[80,80,None]),(105,[100]*3),(120,[100,200,200]),(135,[500]*3)]:
            r=evaluate_risk(parking(),weather(rain))
            self.assertEqual([m['scenario_years'] for m in r['maps'].values()],expected)
    def test_or_and_missing(self):
        p=parking();p.update(urban_flood_100y=1,local_river_flood_200y=1,national_river_flood_200y=None)
        r=evaluate_risk(p,weather(120))
        self.assertEqual(r['reason_codes'],['urban_flood_map','local_river_flood_map','flood_map_unavailable'])
        self.assertTrue(r['excluded'])
        self.assertFalse(evaluate_risk({'near_river':0,'urban_flood_30y':0},weather(60))['excluded'])
        self.assertFalse(evaluate_risk({'near_river':0},weather())['excluded'])
    def test_warning_priority(self):
        for level in ['advisory','warning']:
            self.assertEqual(evaluate_risk({'near_river':1},{'warning_level':level})['reason_code'],'river_adjacent_warning')
            for facility, code in [('underground', 'underground_warning'), ('parking_tower', 'parking_tower_warning')]:
                lot = parking(facility_type=facility)
                result = evaluate_risk(lot, {'warning_level': level})
                self.assertEqual(result['reason_codes'], [code])
                self.assertEqual(result['skipped'], ['weather', 'maps'])
                self.assertFalse(evaluate_risk(lot, weather())['excluded'])
            self.assertFalse(evaluate_risk(parking(facility_type='parking_building'), weather(warning=level))['excluded'])
        self.assertEqual(evaluate_risk({'near_river':1},None)['reason_code'],'warning_unavailable')
        self.assertEqual(evaluate_risk({},None)['reason_code'],'near_river_unavailable')
        self.assertFalse(evaluate_risk(parking(),weather(warning='unknown'))['excluded'])
    def test_missing_and_invalid(self):
        self.assertEqual(evaluate_risk(parking(),None)['reason_code'],'weather_unavailable')
        for i in range(3):
            f=[0]*6;f[i]=None;self.assertTrue(evaluate_risk(parking(),weather(forecast=f))['excluded'])
        self.assertFalse(evaluate_risk(parking(),weather(forecast=[0,0,0,None,None,None]))['excluded'])
        for v in [-1,float('nan'),float('inf')]:
            with self.assertRaises(ValueError):evaluate_risk(parking(),weather(v))

class DatabaseTests(unittest.TestCase):
    def setUp(self):
        root=config.ROOT/'.test_tmp';root.mkdir(exist_ok=True)
        self.temp=tempfile.TemporaryDirectory(dir=root);self.addCleanup(self.temp.cleanup)
        self.db=Path(self.temp.name)/'demo.db';init_db(self.db);import_csv(config.ROOT/'data/demo_parking.csv',self.db)
        # 점수 정책 테스트용 사본만 하천 여부를 통제한다. 실자료 미확인과 분리.
        with closing(sqlite3.connect(self.db)) as c, c:c.execute('UPDATE parking SET near_river=0')
    def score(self,ids,w=None,limits=None):
        rows=get_parking_details(ids,self.db)
        return score_candidates([dict(kakao_id=k,driving_time_min=10,walking_distance_m=100) for r in rows for k in r['kakao_ids']],
          {(r['kma_nx'],r['kma_ny']):weather() if w is None else w for r in rows if r['kma_nx']},
          current={'lon':127,'lat':37},destination={'lon':127.1,'lat':37.1},limits=limits,db=self.db)
    def test_csv_idempotent(self):
        count = import_csv(config.ROOT/'data/demo_parking.csv',self.db)
        with closing(sqlite3.connect(self.db)) as connection:
            ids = [row[0] for row in connection.execute('SELECT parking_id FROM parking ORDER BY parking_id')]
        rows=get_parking_details(ids,self.db);self.assertEqual(len(rows),count)
        self.assertEqual(ids, list(range(1, count + 1)))
        self.assertEqual([r['parking_id'] for r in get_parking_details([5, 1, 5, 999], self.db)], [5, 1])
        self.assertEqual(find_parking(['834448147','18579189'],self.db)['18579189']['parking_id'],5)
    def test_migration(self):
        db=Path(self.temp.name)/'old.db'
        with closing(sqlite3.connect(db)) as c, c:c.execute('create table parking(parking_id integer primary key, name text)');c.execute("insert into parking values(99,'keep')")
        migrate(db, backup_dir=Path(self.temp.name)/'backups');migrate(db, backup_dir=Path(self.temp.name)/'backups')
        with closing(sqlite3.connect(db)) as c, c:self.assertEqual(c.execute('select name,near_river from parking').fetchone(),('keep',None))
    def test_score_alias_max_limits(self):
        r=self.score([1,3,4,5,6,8,9,10]);self.assertEqual(r['count'],5);self.assertFalse(r['needs_more_candidates'])
        self.assertEqual(r['excluded_counts']['same_parking_alias'],1)
        self.assertEqual(self.score([1],limits={'fee_per_hour':2399})['count'],0)
        self.assertEqual(self.score([1],limits={'fee_per_hour':2400})['count'],1)
        self.assertEqual(self.score([1],limits={'walking_distance_m':99})['count'],0)
        self.assertAlmostEqual(calculate_score(3000,400,20),50)
        with closing(sqlite3.connect(self.db)) as c, c:
            c.execute('UPDATE parking SET fee_per_hour=1800 WHERE parking_id IN (3,4,5)')
        self.assertEqual([x['parking_id'] for x in self.score([5,4,3])['recommendations']],[3,4,5])
    def test_no_risk_reentry_and_codes(self):
        with closing(sqlite3.connect(self.db)) as c, c:c.execute('update parking set urban_flood_30y=1 where parking_id=5')
        r=self.score([5],weather(60));self.assertEqual(r['count'],0)
        self.assertEqual(r['excluded'][0]['parking_id'],5)
        self.assertEqual(r['excluded'][0]['reason_code'],'urban_flood_map')
        self.assertTrue(r['needs_more_candidates'])
    def test_rollback(self):
        rows=get_parking_details([1,3],self.db);rows[1]['kakao_ids']=rows[0]['kakao_ids']
        p=Path(self.temp.name)/'bad.csv'
        with p.open('w',encoding='utf-8',newline='') as f:
            w=csv.DictWriter(f,fieldnames=FIELDS);w.writeheader()
            for r in rows:r['kakao_ids']=json.dumps(r['kakao_ids']);w.writerow(r)
        with self.assertRaises(ValueError):import_csv(p,self.db)
    def test_examples(self):
        from demo_example import build_example
        from validation import parse_request

        for rain, warning in ((0, 'none'), (60, 'none'), (105, 'none'), (120, 'none'),
                              (135, 'none'), (0, 'advisory'), (None, 'none'), (0, 'unknown')):
            with self.subTest(rain=rain, warning=warning):
                result = score_candidates(**parse_request(build_example(rain, warning=warning)), db=self.db)
                self.assertLessEqual(result['count'], 5)
                self.assertTrue(all(not row['risk']['excluded'] for row in result['recommendations']))
                if rain is None:
                    self.assertEqual(result['count'], 0)


if __name__=='__main__':unittest.main()
