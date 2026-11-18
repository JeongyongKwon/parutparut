"""지도 판정의 경계·결측·사용자 가정 검증. 외부 통신 없음."""
import unittest
from pyproj import Transformer
from shapely.geometry import box
from shapely.prepared import prep
from shapely import build_area, node
from shapely.geometry import MultiLineString, Point
from import_flood_maps import evaluate_point


class MapImportTests(unittest.TestCase):
    def setUp(self):
        self.row = dict(parking_id=1, address='수원시 권선구', longitude=127, latitude=37)
        self.field = 'urban_flood_30y'
        self.maps = {('41113', self.field): (
            Transformer.from_crs(4326, 4326, always_xy=True),
            [('N330', prep(box(127, 37, 128, 38)))], {'filename': 'fixture.shp'})}

    def test_boundary_and_interval(self):
        result = evaluate_point(self.row, self.field, self.maps)
        self.assertEqual(result['value'], 1)
        self.assertEqual(result['depth_intervals'], ['0.5m 이하'])

    def test_projected_map_boundary(self):
        transformer = Transformer.from_crs(4326, 3857, always_xy=True)
        polygon = box(*transformer.transform(127, 37), *transformer.transform(128, 38))
        self.maps['41113', self.field] = (
            transformer, [('N330', prep(polygon))], {'filename': 'projected.shp'})
        self.assertEqual(evaluate_point(self.row, self.field, self.maps)['value'], 1)
        self.row['longitude'] = 126.5
        self.assertEqual(evaluate_point(self.row, self.field, self.maps)['value'], 0)

    def test_outside_and_missing(self):
        self.row['longitude'] = 126
        self.assertEqual(evaluate_point(self.row, self.field, self.maps)['value'], 0)
        self.row['longitude'] = None
        self.assertIsNone(evaluate_point(self.row, self.field, self.maps)['value'])

    def test_paldal_national_assumption(self):
        self.row.update(address='수원시 팔달구', longitude=None, latitude=None)
        result = evaluate_point(self.row, 'national_river_flood_100y', {})
        self.assertEqual(result['value'], 0)
        self.assertEqual(result['basis'], 'user_assumption_no_national_river')

    def test_missing_map(self):
        self.assertIsNone(evaluate_point(self.row, self.field, {})['value'])

    def test_ring_hole_preserved(self):
        geometry = build_area(node(MultiLineString([
            [(0,0),(4,0),(4,4),(0,4),(0,0)],
            [(1,1),(3,1),(3,3),(1,3),(1,1)]])))
        self.assertTrue(geometry.covers(Point(.5,.5)))
        self.assertFalse(geometry.covers(Point(2,2)))
        self.assertTrue(geometry.covers(Point(1,2)))
