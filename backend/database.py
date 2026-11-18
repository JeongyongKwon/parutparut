"""SQLite 단일 테이블 조회 및 검증된 CSV upsert. 외부 통신 없음."""
import csv
import json
import sqlite3
from contextlib import closing
from pathlib import Path
import config
from validation import location, number
from risk_rules import MAP_FIELDS, NEW_COLUMNS, FACILITY_TYPES

FIELDS = ["parking_id", "kakao_ids", "name", "address", "latitude", "longitude", "fee_per_hour", "capacity",
          "kma_nx", "kma_ny"]
INTEGER_FIELDS = {"parking_id", "fee_per_hour", "capacity", "kma_nx", "kma_ny"}
REAL_FIELDS = {"latitude", "longitude"}
FIELDS += list(NEW_COLUMNS)
INTEGER_FIELDS.update(["near_river", *MAP_FIELDS])


def connect(db=None, *, read_only=False):
    """선택한 기존 DB에 연결한다. 미생성 파일을 빈 DB로 자동 대체하지 않는다."""
    path = Path(config.DB if db is None else db).resolve()
    mode = "ro" if read_only else "rw"
    connection = sqlite3.connect(path.as_uri() + f"?mode={mode}", uri=True)
    connection.row_factory = sqlite3.Row
    return connection


def init_db(db=None):
    """지정 경로에 스키마를 생성한다. 기존 행을 지우지 않는다."""
    path = Path(config.DB if db is None else db)
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path)) as connection:
        with connection:
            connection.executescript((config.ROOT / "schema.sql").read_text(encoding="utf-8"))


def find_parking(kakao_ids, db=None):
    """카카오 문자열 ID 목록 → ID별 주차장 dict. DB 미등록은 결과에서 빠진다."""
    requested = dict.fromkeys(kakao_ids)
    if not requested:
        return {}
    found = {}
    seen = set()
    with closing(connect(db, read_only=True)) as connection:
        for row in connection.execute("SELECT * FROM parking"):
            aliases = parse_aliases(row["kakao_ids"])
            for alias in aliases:
                if alias in seen:
                    raise ValueError(f"서로 다른 주차장에 중복 카카오 ID: {alias}")
                seen.add(alias)
            matches = [alias for alias in aliases if alias in requested]
            if matches:
                item = dict(row, kakao_ids=aliases)
                found.update(dict.fromkeys(matches, item))
    return {key: found[key] for key in requested if key in found}


def parse_aliases(value):
    """JSON 문자열 또는 문자열 배열을 검증한다. 빈 배열은 미확인 ID다."""
    values = json.loads(value) if isinstance(value, str) else value
    if not isinstance(values, list) or any(not isinstance(v, str) or not v.strip() or v != v.strip() for v in values):
        raise ValueError('kakao_ids는 공백 없는 문자열 ID 배열이어야 합니다')
    if len(set(values)) != len(values):
        raise ValueError('행 안의 카카오 ID 중복')
    return values


def decode_row(row):
    item = dict(row)
    item['kakao_ids'] = parse_aliases(item['kakao_ids'])
    return item


def get_parking_details(parking_ids, db=None):
    """내부 정수 ID 목록 → 상세정보 목록. 입력 순서 유지, 중복 제거, 미등록 생략."""
    ids = list(parking_ids)
    if any(type(value) is not int or value <= 0 for value in ids):
        raise ValueError("parking_id는 양수 정수")
    ids = list(dict.fromkeys(ids))
    if not ids:
        return []
    found = {}
    with closing(connect(db, read_only=True)) as connection:
        chunk_size = connection.getlimit(sqlite3.SQLITE_LIMIT_VARIABLE_NUMBER)
        for start in range(0, len(ids), chunk_size):
            chunk = ids[start:start + chunk_size]
            marks = ",".join("?" for _ in chunk)
            for row in connection.execute(f"SELECT * FROM parking WHERE parking_id IN ({marks})", chunk):
                found[row["parking_id"]] = decode_row(row)
    return [found[pid] for pid in ids if pid in found]


def import_csv(path, db=None, *, replace_demo=False):
    """CSV를 검증한 뒤 저장한다. replace_demo는 DB_demo의 목록 전체를 동기화한다."""
    if replace_demo and Path(config.DB if db is None else db).resolve() != config.DB_demo.resolve():
        raise ValueError('전체 목록 교체는 DB_demo에서만 가능합니다')
    with open(path, encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != FIELDS:
            raise ValueError("CSV 헤더/순서 불일치")
        rows = list(reader)
    ids = set()
    for row in rows:
        if None in row or any(value is None for value in row.values()):
            raise ValueError("CSV 열 수 불일치")
        for field, value in row.items():
            value = value.strip()
            if value in ('', 'NULL') or (field == 'capacity' and value.lower() == 'unknown'):
                row[field] = 'unknown' if field == 'facility_type' and value == 'NULL' else None
            elif field in INTEGER_FIELDS:
                row[field] = int(value)
            elif field in REAL_FIELDS:
                row[field] = float(value)
            else:
                row[field] = value
        if row["parking_id"] is None or row["parking_id"] <= 0 or row["parking_id"] in ids:
            raise ValueError("내부 ID 누락/중복/범위 오류")
        ids.add(row["parking_id"])
        row['kakao_ids'] = json.dumps(parse_aliases(row['kakao_ids'] or '[]'))
        if (row['longitude'] is None) != (row['latitude'] is None):
            raise ValueError('위경도는 함께 값 또는 함께 NULL')
        if row['longitude'] is not None:
            location({"lon": row["longitude"], "lat": row["latitude"]})
        for field in ["fee_per_hour", "capacity", "kma_nx", "kma_ny"]:
            number(row[field], field, optional=True)
        if row['facility_type'] not in FACILITY_TYPES:
            raise ValueError('facility_type 오류')
        if any(row[f] not in (0,1,None) for f in ['near_river',*MAP_FIELDS]):
            raise ValueError('포함값은 0/1/빈칸')
        if not row["name"]:
            raise ValueError("이름 누락")
        if (row["kma_nx"] is None) != (row["kma_ny"] is None) or any(row[key] is not None and row[key] <= 0 for key in ("kma_nx", "kma_ny")):
            raise ValueError("nx/ny는 함께 양수 또는 함께 빈칸")
    updates = ",".join(f"{field}=excluded.{field}" for field in FIELDS[1:])
    with closing(connect(db)) as connection:
        with connection:
            connection.execute('BEGIN IMMEDIATE')
            if replace_demo:
                if not rows:
                    raise ValueError('빈 CSV로 DB_demo를 교체할 수 없습니다')
                connection.execute('DELETE FROM parking')
            aliases_by_parking = dict(connection.execute('SELECT parking_id, kakao_ids FROM parking'))
            aliases_by_parking.update((row['parking_id'], row['kakao_ids']) for row in rows)
            owners = set()
            for aliases in aliases_by_parking.values():
                for alias in parse_aliases(aliases):
                    if alias in owners:
                        raise ValueError(f'카카오 ID가 여러 주차장에 중복됨: {alias}')
                    owners.add(alias)
            connection.executemany(f"INSERT INTO parking ({','.join(FIELDS)}) VALUES ({','.join('?' for _ in FIELDS)}) ON CONFLICT(parking_id) DO UPDATE SET {updates}",
                                   [[row[field] for field in FIELDS] for row in rows])
    return len(rows)
