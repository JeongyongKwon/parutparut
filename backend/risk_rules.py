"""사용자 승인 프로토타입 기준. 공식 확률강우량 표가 아니다."""
YEARS = (30, 50, 80, 100, 200, 500)
HOURLY_THRESHOLDS = (60, 75, 90, 105, 120, 135)
CUMULATIVE_THRESHOLDS = (240, 260, 280, 310, 340, 370)
MAP_YEARS = {'urban': (30,50,80,100,500), 'local_river': (50,80,100,200,500), 'national_river': (100,200,500)}
MAP_FIELDS = [f'{kind}_flood_{year}y' for kind, years in MAP_YEARS.items() for year in years]
FACILITY_TYPES = ('outdoor_open','outdoor_covered','building_attached','parking_building','parking_tower','underground','mixed','unknown')
NEW_COLUMNS = {'near_river': 'INTEGER CHECK(near_river IN (0,1))',
    'facility_type': "TEXT NOT NULL DEFAULT 'unknown' CHECK(facility_type IN (" + ','.join(repr(v) for v in FACILITY_TYPES) + '))',
    **{field: f'INTEGER CHECK({field} IN (0,1))' for field in MAP_FIELDS}}
