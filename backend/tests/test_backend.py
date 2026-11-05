import csv
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest
import config
from cli import run_example
from database import FIELDS, connect, get_parking_details, import_csv, init_db
from evaluate_risk import evaluate_risk, select_scenario, WEATHER_MESSAGE
from score_candidates import calculate_score, ranking_key, score_candidates
from validation import parse_request


def weather(current=0, forecast=None):
    return dict(current_mm_h=current, forecast_mm_h=[0]*6 if forecast is None else forecast,
                recent_cum_mm=None, window_h=None, degraded=False, source="TEST")


def depths(values=(0,.1,.3,.5,.8)):
    return dict(zip(FIELDS[11:],values))


class RiskTests(unittest.TestCase):
    def test_hourly_boundaries(self):
        for value, expected in [(0,None),(59.999,None),(60,30),(74.999,30),(75,50),(90,80),(105,100),(120,500),(135,500),(1000,500)]:
            with self.subTest(value=value): self.assertEqual(select_scenario(value),expected)

    def test_cumulative_boundaries(self):
        for value, expected in [(0,None),(239.999,None),(240,30),(259.999,30),(260,50),(280,80),(310,100),(340,500),(370,500),(1000,500)]:
            with self.subTest(value=value): self.assertEqual(select_scenario(value,True),expected)

    def test_cumulative_and_current_separate(self):
        risk=evaluate_risk(depths(),weather(120,[60]*6))
        self.assertEqual([row['cumulative_mm'] for row in risk['timeline']],[None,60,120,180,240,300,360])
        self.assertEqual(risk['timeline'][-1]['hourly_scenario'],30)
        self.assertEqual(risk['timeline'][-1]['scenario_years'],500)
        self.assertEqual(risk['decisive_hour'],0)

    def test_max_depth_not_max_year(self):
        risk=evaluate_risk(depths((.8,.2,.1,.3,.4)),weather(60,[120,0,0,0,0,0]))
        self.assertEqual((risk['depth_m'],risk['decisive_hour'],risk['scenario_years']),(.8,0,30))
        risk=evaluate_risk(depths(),weather(0,[60]*6))
        self.assertEqual(risk['decisive_hour'],6)

    def test_grade_boundaries(self):
        for depth, grade in [(0,'neutral'),(.001,'dangerous'),(.49999,'dangerous'),(.5,'very_dangerous')]:
            self.assertEqual(evaluate_risk(depths([depth]*5),weather(60))['grade'],grade)

    def test_below_threshold_is_not_db_zero(self):
        result=evaluate_risk(depths(),weather())
        self.assertEqual(result['grade'],'neutral')
        self.assertIsNone(result['depth_m'])
        self.assertEqual(result['reason'],'below_threshold')
        self.assertEqual(evaluate_risk(depths(),weather(60))['depth_m'],0)

    def test_null_weather_and_metadata(self):
        for item in [None,{},weather(None),dict(current_mm_h=0,forecast_mm_h=None),weather(0,[0,0,None,0,0,0])]:
            result=evaluate_risk(depths(),item)
            self.assertEqual(result['status'],'weather_unavailable')
            self.assertIsNone(result['grade'])
            self.assertEqual(result['message'],WEATHER_MESSAGE)
        self.assertEqual(evaluate_risk(depths(),weather())['weather_metadata'],{'degraded':False,'source':'TEST'})

    def test_ignored_recent_and_missing_depth(self):
        self.assertEqual(evaluate_risk(depths(),weather())['status'],'evaluated')
        w=weather(); w.update(recent_cum_mm=99999,window_h=24)
        self.assertEqual(evaluate_risk(depths(),w)['grade'],'neutral')
        self.assertEqual(evaluate_risk(depths([None]*5),weather(60))['status'],'flood_data_unavailable')

    def test_invalid_weather(self):
        for item in [weather(-1),weather(float('nan')),weather(float('inf')),weather('60'),weather(True),weather(0,[0]*5),weather(None,[0,0,-1,0,0,0])]:
            with self.assertRaises(ValueError): evaluate_risk(depths(),item)


class DatabaseAndScoringTests(unittest.TestCase):
    def setUp(self):
        root=config.ROOT / '.test_tmp'; root.mkdir(exist_ok=True)
        self.temp=tempfile.TemporaryDirectory(dir=root)
        self.addCleanup(self.temp.cleanup)
        self.db=Path(self.temp.name)/'test.db'
        init_db(self.db)
        import_csv(config.ROOT/'data/demo_parking.csv',self.db)

    def score(self,ids, w=None, limits=None, **changes):
        args=dict(candidates=[dict(kakao_id=f'demo-kakao-{i:03}',driving_time_min=10,walking_distance_m=100) for i in ids],
                  weather_by_grid={(60,121):weather(60) if w is None else w},current={'lon':127,'lat':37},destination={'lon':128,'lat':38},limits=limits,db=self.db)
        args.update(changes)
        return score_candidates(**args)

    def test_seed_schema_and_empty_real(self):
        import_csv(config.ROOT/'data/demo_parking.csv',self.db)
        with closing(connect(self.db)) as conn, conn:
            self.assertEqual(conn.execute('SELECT count(*) FROM parking').fetchone()[0],30)
            self.assertEqual([row[1] for row in conn.execute('PRAGMA table_info(parking)')],FIELDS)
            with self.assertRaises(sqlite3.IntegrityError): conn.execute('UPDATE parking SET fee_per_hour=-1 WHERE parking_id=1')
        empty=Path(self.temp.name)/'real.db'; init_db(empty)
        result=self.score([1],db=empty)
        self.assertEqual(result['count'],0)
        self.assertEqual(result['excluded_counts'],{'db_unregistered':1})

    def test_neutral_two_vs_three(self):
        result=self.score([1,6,2,3,4])
        self.assertEqual(result['neutral_count'],2)
        self.assertEqual(result['count'],4)
        self.assertIn('very_dangerous',result['excluded_counts'])
        result=self.score([1,6,11,2,3])
        self.assertEqual(result['count'],3)
        self.assertEqual(result['excluded_counts']['dangerous_neutral_threshold'],2)

    def test_missing_weather_does_not_count_neutral(self):
        result=self.score([1,6,2,27])
        self.assertEqual(result['neutral_count'],2)
        self.assertEqual(result['count'],4)
        missing=next(row for row in result['recommendations'] if row['parking_id']==27)
        self.assertEqual(missing['warning'],WEATHER_MESSAGE)
        self.assertEqual(missing['risk']['status'],'weather_unavailable')

    def test_null_depth_excluded(self):
        with closing(connect(self.db)) as conn, conn: conn.execute('UPDATE parking SET flood_depth_30y_m=NULL WHERE parking_id=1')
        self.assertEqual(self.score([1])['excluded_counts'],{'flood_data_unavailable':1})

    def test_limits_equal_omitted_exceeded(self):
        self.assertEqual(self.score([1])['count'],1)
        self.assertEqual(self.score([1],limits={'fee_per_hour':1000,'driving_time_min':10,'walking_distance_m':100})['count'],1)
        for field,value in [('fee_per_hour',999),('driving_time_min',9),('walking_distance_m',99)]:
            self.assertEqual(self.score([1],limits={field:value})['excluded_counts'],{field+'_limit':1})
        with self.assertRaises(ValueError): self.score([1],limits={'fee_per_hour':-1})

    def test_free_zero_routes_and_invalid_input(self):
        with closing(connect(self.db)) as conn, conn:
            conn.execute('UPDATE parking SET fee_per_hour=0 WHERE parking_id=1')
        result=self.score([],candidates=[dict(kakao_id='demo-kakao-001',driving_time_min=0,walking_distance_m=0)],
                          limits={'fee_per_hour':0,'driving_time_min':0,'walking_distance_m':0})
        self.assertAlmostEqual(result['recommendations'][0]['score'],100)
        for value in (-1,float('nan'),float('inf'),'10',True):
            with self.assertRaises(ValueError): self.score([],candidates=[dict(kakao_id='x',driving_time_min=value)])
        with self.assertRaises(ValueError): self.score([1],current={'lon':190,'lat':37})

    def test_init_preserves_rows_and_csv_invalid(self):
        init_db(self.db)
        self.assertEqual(len(get_parking_details(range(1,31),self.db)),30)
        path=Path(self.temp.name)/'invalid.csv'
        for depth in ('nan', '-0.1', 'inf'):
            row=get_parking_details([1],self.db)[0]
            row['flood_depth_30y_m']=depth
            with path.open('w',encoding='utf-8',newline='') as stream:
                writer=csv.DictWriter(stream,fieldnames=FIELDS); writer.writeheader(); writer.writerow(row)
            with self.assertRaises(ValueError): import_csv(path,self.db)
        self.assertEqual(get_parking_details([1],self.db)[0]['flood_depth_30y_m'],0)

    def test_missing_price_route_unregistered(self):
        with closing(connect(self.db)) as conn, conn: conn.execute('UPDATE parking SET fee_per_hour=NULL WHERE parking_id=1')
        self.assertIn('fee_per_hour_missing',self.score([1])['excluded_counts'])
        result=self.score([],candidates=[{'kakao_id':'demo-kakao-002','walking_distance_m':10},{'kakao_id':'unknown'}])
        self.assertEqual(result['excluded_counts'],{'driving_time_min_missing':1,'db_unregistered':1})

    def test_duplicates_conflict(self):
        self.assertEqual(self.score([1,1])['duplicate_count'],1)
        with self.assertRaises(ValueError): self.score([],candidates=[{'kakao_id':'x','driving_time_min':1},{'kakao_id':'x','driving_time_min':2}])

    def test_score_zero_ties_top_five(self):
        self.assertAlmostEqual(calculate_score(0,0,0),100)
        self.assertAlmostEqual(calculate_score(3000,400,20),50)
        self.assertEqual([r['parking_id'] for r in self.score([3,2,1],w=weather())['recommendations']],[1,2,3])
        self.assertEqual(self.score(range(1,25),w=weather())['count'],5)
        rows=[dict(score=10,fee_per_hour=p,walking_distance_m=w,driving_time_min=d,parking_id=i) for p,w,d,i in [(2,0,0,1),(1,2,0,2),(1,1,2,4),(1,1,2,3),(1,1,1,5)]]
        self.assertEqual([r['parking_id'] for r in sorted(rows,key=ranking_key)],[5,3,4,2,1])

    def test_unique_transaction_rollback_and_details(self):
        path=Path(self.temp.name)/'conflict.csv'
        rows=get_parking_details([1,2],self.db)
        rows[0]['name']='changed'; rows[1]['kakao_id']=rows[0]['kakao_id']
        with path.open('w',encoding='utf-8',newline='') as stream:
            writer=csv.DictWriter(stream,fieldnames=FIELDS); writer.writeheader(); writer.writerows(rows)
        with self.assertRaises(sqlite3.IntegrityError): import_csv(path,self.db)
        self.assertNotEqual(get_parking_details([1],self.db)[0]['name'],'changed')
        self.assertEqual([r['parking_id'] for r in get_parking_details([2,1,2,999],self.db)],[2,1])

    def test_examples_and_parser(self):
        for path in (config.ROOT/'data').glob('*.json'):
            result=run_example(path,self.db)
            self.assertLessEqual(result['count'],5)
            self.assertEqual(result,run_example(path,self.db))
        result=run_example(db=self.db)
        self.assertGreaterEqual(result['neutral_count'],3)
        self.assertIn('dangerous_neutral_threshold',result['excluded_counts'])
        few=run_example(config.ROOT/'data/demo_few_neutral.json',self.db)
        self.assertLess(few['neutral_count'],3)
        self.assertTrue(any(r['risk']['grade']=='dangerous' for r in few['recommendations']))
        with self.assertRaises(ValueError): parse_request({'weather_by_grid':[{'nx':0,'ny':1}]})


if __name__ == '__main__': unittest.main()
