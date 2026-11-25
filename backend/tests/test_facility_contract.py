"""혼합시설 우선순위 회귀 검증."""
import unittest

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

