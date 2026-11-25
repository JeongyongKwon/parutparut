"""시간대별 침수지도와 미확인 하천 인접 여부의 회귀 검증."""
import unittest

from evaluate_risk import evaluate_risk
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


