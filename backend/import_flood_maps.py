"""로컬 침수지도와 대표 좌표를 대조해 데모 DB 포함 필드를 갱신한다."""
import csv
import hashlib
import json
import sqlite3
from collections import Counter
from contextlib import closing
from datetime import datetime
from pathlib import Path, PurePosixPath
from shutil import copyfileobj
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import shapefile
from pyproj import CRS, Transformer
from shapely.geometry import Point, MultiLineString
from shapely import build_area, node
from shapely.prepared import prep

from database import connect
from risk_rules import MAP_FIELDS, MAP_YEARS

ROOT = Path(__file__).resolve().parent
DISTRICT_CODES = {'장안구': '41111', '권선구': '41113', '팔달구': '41115', '영통구': '41117'}
NO_NATIONAL_MAP_DISTRICTS = {'41111', '41115', '41117'}
INTERVALS = dict(zip(('N330','N331','N332','N333','N334'),
                    ('0.5m 이하','0.5~1.0m','1.0~2.0m','2.0~5.0m','5.0m 이상')))
SHAPEFILE_SUFFIXES = ('.cpg', '.dbf', '.prj', '.shp', '.shx')


def _shapefile_hashes(path):
    hashes = {}
    for suffix in SHAPEFILE_SUFFIXES:
        component = path.with_suffix(suffix)
        if component.is_file():
            with component.open('rb') as stream:
                hashes[suffix] = hashlib.file_digest(stream, 'sha256').hexdigest()
    return hashes


def load_zip_maps(archives, *, parking_rows=None):
    """원본 ZIP에서 SHP 구성 파일을 임시로 풀어 판정에 필요한 도형을 읽는다."""
    with TemporaryDirectory(prefix='parkcast-maps-') as temporary:
        folder = Path(temporary)
        for path in sorted(archives.rglob('*.zip')):
            with ZipFile(path) as archive:
                for member in archive.infolist():
                    name = PurePosixPath(member.filename.replace('\\', '/')).name
                    if member.is_dir() or Path(name).suffix.lower() not in SHAPEFILE_SUFFIXES:
                        continue
                    if ':' in name:
                        raise ValueError(f'잘못된 지도 파일 이름: {member.filename}')
                    with archive.open(member) as source, (folder / name).open('xb') as target:
                        copyfileobj(source, target)
        return load_maps(folder, parking_rows=parking_rows)


def load_maps(folder, *, parking_rows=None):
    """SHP별 도형과 출처를 읽는다. parking_rows를 넘기면 그 대표점만 평가할 수 있다."""
    maps, manifest = {}, []
    for path in sorted(folder.glob('*.shp')):
        parts = path.stem.split('_')
        district, year = parts[-2], int(parts[-1])
        kind = 'urban' if parts[0] == 'CFM' else 'local_river' if parts[2] == 'RGN' else 'national_river'
        if district not in DISTRICT_CODES.values() or year not in MAP_YEARS[kind]:
            raise ValueError(f'예상하지 않은 지도: {path.name}')
        crs = CRS.from_wkt(path.with_suffix('.prj').read_text())
        transformer = Transformer.from_crs(4326, crs, always_xy=True)
        points = None if parking_rows is None else [
            transformer.transform(row['longitude'], row['latitude'], errcheck=True)
            for row in parking_rows
            if row['latitude'] is not None and any(
                code == district and name in (row['address'] or '')
                for name, code in DISTRICT_CODES.items()
            )
        ]
        polygons = []
        with shapefile.Reader(str(path)) as reader:
            for record in reader.iterShapeRecords():
                if str(record.record['SGG_CD']) != district or int(record.record['FLDLV_FREQ']) != year:
                    raise ValueError(f'파일명/속성 불일치: {path.name}')
                if record.shape.shapeType == 0:
                    continue
                if points is not None:
                    min_x, min_y, max_x, max_y = record.shape.bbox
                    if not any(min_x <= x <= max_x and min_y <= y <= max_y for x, y in points):
                        continue
                # pyshp의 구멍 표본점 탐색은 일부 원본 링에서 실패한다.
                # GEOS build_area는 중첩 링을 구멍으로 유지하며 면을 구성한다.
                bounds = list(record.shape.parts) + [len(record.shape.points)]
                rings = [record.shape.points[a:b] for a, b in zip(bounds, bounds[1:]) if b-a >= 4]
                geometry = build_area(node(MultiLineString(rings)))
                if not geometry.is_valid:
                    raise ValueError(f'유효하지 않은 도형: {path.name}')
                polygons.append((str(record.record['SEG_CODE']), prep(geometry)))
        print('지도 검증: ' + path.name, flush=True)
        entry = {'filename': path.name, 'crs': crs.to_string(),
                 'geometry_processing': 'GEOS node + build_area: intersections noded, nested rings preserved as holes',
                 'sha256': _shapefile_hashes(path),
                 'geometry_count': len(polygons),
                 'geometry_scope': 'all' if points is None else 'record_bounds_cover_a_parking_point'}
        key = (district, f'{kind}_flood_{year}y')
        if key in maps:
            raise ValueError(f'중복 지도: {key}')
        maps[key] = (transformer, polygons, entry)
        manifest.append(entry)
    return maps, manifest


def evaluate_point(row, field, maps):
    """WGS84 대표점 → 포함 1/밖 0/좌표 또는 지도 미확보 None과 판정 근거."""
    district = next((code for name, code in DISTRICT_CODES.items() if name in (row['address'] or '')), None)
    detail = {'parking_id': row['parking_id'], 'field': field, 'value': None}
    if district in NO_NATIONAL_MAP_DISTRICTS and field.startswith('national_river_'):
        return dict(detail, value=0, basis='user_assumption_no_national_river', source=None)
    if row['longitude'] is None or row['latitude'] is None:
        return dict(detail, basis='coordinates_missing', source=None)
    if (district, field) not in maps:
        return dict(detail, basis='map_missing', source=None)
    transform, polygons, source = maps[district, field]
    point = Point(*transform.transform(row['longitude'], row['latitude'], errcheck=True))
    codes = sorted({code for code, polygon in polygons if polygon.covers(point)})
    # 경계도 포함. 도형 밖 0은 사용자가 확인한 해당 구 지도 전체 범위 가정이다.
    return dict(detail, value=int(bool(codes)), basis='point_in_polygon' if codes else 'outside_polygons_user_coverage_assumption',
                source=source['filename'], longitude=row['longitude'], latitude=row['latitude'],
                seg_codes=codes, depth_intervals=[INTERVALS.get(code, 'unknown') for code in codes],
                interval_mapping_status='user_supplied_provisional_not_officially_verified')


def main():
    """DB_demo만 백업 후 갱신하고 재입력용 CSV와 필드별 근거를 동기화한다."""
    db = ROOT / 'data/DB_demo.db'
    with closing(connect(db)) as connection:
        rows = [dict(row) for row in connection.execute('SELECT * FROM parking ORDER BY parking_id')]
        extracted = ROOT / 'data/private/flood_maps/extracted'
        if any(extracted.glob('*.shp')):
            maps, manifest = load_maps(extracted, parking_rows=rows)
        else:
            maps, manifest = load_zip_maps(ROOT / '지도', parking_rows=rows)
        expected = {(district, field) for district in DISTRICT_CODES.values() for field in MAP_FIELDS
                    if not (district in NO_NATIONAL_MAP_DISTRICTS and field.startswith('national_river_'))}
        if missing := expected - maps.keys():
            labels = ', '.join(f'{district}/{field}' for district, field in sorted(missing))
            raise ValueError(f'데모 공간 분석에 필요한 지도 파일 누락: {labels}')
        evaluations = [[evaluate_point(row, field, maps) for field in MAP_FIELDS] for row in rows]
        evidence = [item for parking in evaluations for item in parking]
        backup = ROOT / 'backups' / ('DB_demo_before_maps_' + datetime.now().strftime('%Y%m%d_%H%M%S_%f') + '.db')
        backup.parent.mkdir(exist_ok=True)
        with closing(sqlite3.connect(backup)) as target:
            connection.backup(target)
        assignments = ', '.join(f'{field}=?' for field in MAP_FIELDS)
        with connection:
            connection.executemany(f'UPDATE parking SET {assignments} WHERE parking_id=?',
                                   ((*[item['value'] for item in items], row['parking_id'])
                                    for row, items in zip(rows, evaluations)))
        rows = [dict(row) for row in connection.execute('SELECT * FROM parking ORDER BY parking_id')]
    with (ROOT / 'data/demo_parking.csv').open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows({key: value if value is not None else 'NULL'
                          for key, value in row.items()} for row in rows)
    evidence_path = ROOT / 'data/v2_field_evidence.json'
    old = json.loads(evidence_path.read_text(encoding='utf-8'))
    old = [item for item in old if item['field'] not in MAP_FIELDS]
    evidence_path.write_text(json.dumps(old + evidence, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    report = {'checked_on': datetime.now().isoformat(), 'spatial_analysis_performed': True,
              'files': manifest, 'summary': dict(Counter(item['basis'] for item in evidence)),
              'missing_coordinate_ids': [row['parking_id'] for row in rows if row['latitude'] is None],
              'depth_storage': 'v2_field_evidence.json: original SEG_CODE and provisional interval; no scalar depth columns'}
    (ROOT / 'data/map_manifest.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({key: value for key, value in report.items() if key != 'files'}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
