"""사용자 승인 프로토타입 기준. 공식 확률강우량 표가 아니다."""
YEARS = (30, 50, 80, 100, 200, 500)
HOURLY_THRESHOLDS = (60, 75, 90, 105, 120, 135)
CUMULATIVE_THRESHOLDS = (240, 260, 280, 310, 340, 370)
MAP_YEARS = {'urban': (30,50,80,100,500), 'local_river': (50,80,100,200,500), 'national_river': (100,200,500)}
MAP_FIELDS = [f'{kind}_flood_{year}y' for kind, years in MAP_YEARS.items() for year in years]
FACILITY_TYPES = ('underground','parking_building','outdoor_open','outdoor_covered','unknown')
FACILITY_LABELS = dict(zip(FACILITY_TYPES, ('지하','지상건물','야외','지붕이 있는 야외','unknown')))


def collapse_facility_types(parts):
    """확인한 주차공간을 단일 분류로 통합. 지하 > 야외 > 지붕 야외 > 건물.

    지하가 확인되면 나머지 구역이 미확인이어도 지하다.
    그 외에는 미확인 구역이 있으면 전체 구조를 추정하지 않는다.
    """
    parts = set(parts)
    if not parts.issubset(FACILITY_TYPES):
        raise ValueError('facility_type 오류')
    if 'underground' in parts:
        return 'underground'
    if not parts or 'unknown' in parts:
        return 'unknown'
    return next(t for t in ('outdoor_open','outdoor_covered','parking_building') if t in parts)
NEW_COLUMNS = {'near_river': 'INTEGER CHECK(near_river IN (0,1))',
    'facility_type': "TEXT NOT NULL DEFAULT 'unknown' CHECK(facility_type IN (" + ','.join(repr(v) for v in FACILITY_TYPES) + '))',
    **{field: f'INTEGER CHECK({field} IN (0,1))' for field in MAP_FIELDS}}
