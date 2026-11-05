"""SQLite 단일 테이블 조회 및 검증된 CSV upsert. 외부 통신 없음."""
import csv
import sqlite3
from contextlib import closing
from pathlib import Path
import config
from validation import location, number

FIELDS = ["parking_id", "kakao_id", "name", "address", "latitude", "longitude", "fee_per_hour", "capacity",
          "roof_type", "kma_nx", "kma_ny", *[f"flood_depth_{year}y_m" for year in (30, 50, 80, 100, 500)]]
INTEGER_FIELDS = {"parking_id", "fee_per_hour", "capacity", "kma_nx", "kma_ny"}
REAL_FIELDS = {"latitude", "longitude", *FIELDS[11:]}


def connect(db=None):
    """선택한 기존 DB에 연결한다. 미생성 파일을 빈 DB로 자동 대체하지 않는다."""
    path = Path(config.DB if db is None else db).resolve()
    connection = sqlite3.connect(path.as_uri() + "?mode=rw", uri=True)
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
    with closing(connect(db)) as connection:
        return {place_id: dict(row) for place_id in dict.fromkeys(kakao_ids)
                if (row := connection.execute("SELECT * FROM parking WHERE kakao_id=?", (place_id,)).fetchone()) is not None}


def get_parking_details(parking_ids, db=None):
    """내부 정수 ID 목록 → 상세정보 목록. 입력 순서 유지, 중복 제거, 미등록 생략."""
    ids = list(dict.fromkeys(parking_ids))
    if any(type(value) is not int or value <= 0 for value in ids):
        raise ValueError("parking_id는 양수 정수")
    with closing(connect(db)) as connection:
        return [dict(row) for value in ids if (row := connection.execute("SELECT * FROM parking WHERE parking_id=?", (value,)).fetchone()) is not None]


def import_csv(path, db=None):
    """UTF-8 CSV 전체 검증 후 내부 ID로 upsert한다. 오류면 전체 rollback, 빈칸은 NULL."""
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
            row[field] = None if value == "" else int(value) if field in INTEGER_FIELDS else float(value) if field in REAL_FIELDS else value
        if row["parking_id"] is None or row["parking_id"] <= 0 or row["parking_id"] in ids:
            raise ValueError("내부 ID 누락/중복/범위 오류")
        ids.add(row["parking_id"])
        location({"lon": row["longitude"], "lat": row["latitude"]})
        for field in ["fee_per_hour", "capacity", "kma_nx", "kma_ny", *FIELDS[11:]]:
            number(row[field], field, optional=True)
        if not row["name"] or row["roof_type"] not in {"ground", "underground", "mixed", "unknown"}:
            raise ValueError("이름/roof_type 오류")
        if (row["kma_nx"] is None) != (row["kma_ny"] is None) or any(row[key] is not None and row[key] <= 0 for key in ("kma_nx", "kma_ny")):
            raise ValueError("nx/ny는 함께 양수 또는 함께 빈칸")
    updates = ",".join(f"{field}=excluded.{field}" for field in FIELDS[1:])
    with closing(connect(db)) as connection:
        with connection:
            connection.executemany(f"INSERT INTO parking ({','.join(FIELDS)}) VALUES ({','.join('?' for _ in FIELDS)}) ON CONFLICT(parking_id) DO UPDATE SET {updates}",
                                   [[row[field] for field in FIELDS] for row in rows])
    return len(rows)
