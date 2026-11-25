"""침수지도·호우특보·점수와 실제 DB 조회의 오프라인 회귀 테스트."""
import unittest
from unittest.mock import patch

from config import DB_real
from database import find_parking, get_parking_details
from evaluate_risk import evaluate_risk,select_scenario
from risk_rules import MAP_FIELDS,YEARS,HOURLY_THRESHOLDS,CUMULATIVE_THRESHOLDS
from score_candidates import calculate_score, score_candidates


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

class DatabaseLookupTests(unittest.TestCase):
    def test_lookup_order_and_kakao_aliases(self):
        rows = get_parking_details([5, 1, 5, 999], DB_real)
        self.assertEqual([row["parking_id"] for row in rows], [5, 1])
        matches = find_parking(["834448147", "18579189"], DB_real)
        self.assertEqual({alias: row["parking_id"] for alias, row in matches.items()},
                         {"834448147": 5, "18579189": 5})


class ScoringTests(unittest.TestCase):
    def setUp(self):
        self.lots = {
            parking_id: parking(
                parking_id=parking_id, name=f"주차장 {parking_id}", kakao_ids=[str(parking_id)],
                fee_per_hour=2400, kma_nx=61, kma_ny=121,
            )
            for parking_id in (1, 3, 4, 5, 6, 8, 9, 10)
        }
        self.lots[5]["kakao_ids"].append("5-alt")

    def score(self, ids, w=None, limits=None):
        matched = {
            alias: self.lots[parking_id]
            for parking_id in ids
            for alias in self.lots[parking_id]["kakao_ids"]
        }
        candidates = [
            dict(kakao_id=alias, driving_time_min=10, walking_distance_m=100)
            for alias in matched
        ]
        with patch("score_candidates.find_parking", return_value=matched):
            return score_candidates(
                candidates, {(61, 121): weather() if w is None else w},
                current={"lon": 127, "lat": 37}, destination={"lon": 127.1, "lat": 37.1},
                limits=limits,
            )

    def test_score_alias_max_limits(self):
        r=self.score([1,3,4,5,6,8,9,10]);self.assertEqual(r['count'],5);self.assertFalse(r['needs_more_candidates'])
        self.assertEqual(r['excluded_counts']['same_parking_alias'],1)
        self.assertEqual(self.score([1],limits={'fee_per_hour':2399})['count'],0)
        self.assertEqual(self.score([1],limits={'fee_per_hour':2400})['count'],1)
        self.assertEqual(self.score([1],limits={'walking_distance_m':99})['count'],0)
        self.assertAlmostEqual(calculate_score(3000,400,20),50)
        for parking_id in (3, 4, 5):
            self.lots[parking_id]["fee_per_hour"] = 1800
        self.assertEqual([x['parking_id'] for x in self.score([5,4,3])['recommendations']],[3,4,5])

    def test_no_risk_reentry_and_codes(self):
        self.lots[5]["urban_flood_30y"] = 1
        r=self.score([5],weather(60));self.assertEqual(r['count'],0)
        self.assertEqual(r['excluded'][0]['parking_id'],5)
        self.assertEqual(r['excluded'][0]['reason_code'],'urban_flood_map')
        self.assertTrue(r['needs_more_candidates'])


if __name__=='__main__':unittest.main()
