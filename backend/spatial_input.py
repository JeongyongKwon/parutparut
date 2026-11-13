"""확보한 GIS 도형을 전달받는 입력 경계. 원자료 다운로드/추측은 하지 않는다."""
def map_membership(lon, lat, *, source_crs, coverage_geometry, flood_geometries):
    """WGS84 대표점 → 지도 CRS 변환 후 포함 1/비포함 0/자료 불명 None.

    geometry는 GeoJSON geometry dict. coverage는 반드시 실제 분석 범위여야 한다.
    침수 도형 경계도 포함하며 빈 도형 목록과 미확보(None)를 구분한다.
    shapely/pyproj는 GIS 처리 환경에서만 필요하다.
    """
    from validation import location
    location({'lon':lon,'lat':lat})
    if source_crs is None or coverage_geometry is None or flood_geometries is None:return None
    from shapely.geometry import shape, Point
    from pyproj import Transformer
    x,y=Transformer.from_crs('EPSG:4326',source_crs,always_xy=True).transform(lon,lat,errcheck=True)
    point=Point(x,y);coverage=shape(coverage_geometry)
    if not coverage.is_valid:raise ValueError('잘못된 분석범위 도형')
    if not coverage.covers(point):return None
    shapes=[shape(g) for g in flood_geometries]
    if any(not g.is_valid for g in shapes):raise ValueError('잘못된 침수 도형')
    return int(any(g.covers(point) for g in shapes))
