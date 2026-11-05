"""SQLite 구현체 (개발용 샘플 DB / BE 분 초기 DB).

⚠️ 테이블·컬럼 이름이 바뀌면 이 파일의 SQL 과 _row_to_* 함수만 고친다.
- 읽기 전용으로 연다 (mode=ro). 이 코드는 DB를 수정하지 않는다.
- SQL 은 항상 ? 바인딩을 쓴다. 문자열을 이어붙여 만들지 않는다.
- sqlite3 는 동기 라이브러리라 asyncio.to_thread 로 감싸 서버가 멈추지 않게 한다.
"""
import asyncio
import json
import sqlite3
from contextlib import closing
from pathlib import Path

from app.schemas import FloodRecord, Parking

PARKING_COLS = "*"
CHUNK = 500  # SQLite 변수 개수 한도 보호


def _chunks(items: list, n: int = CHUNK):
    for i in range(0, len(items), n):
        yield items[i : i + n]


def _row_to_parking(r: sqlite3.Row) -> Parking:
    data = dict(r)
    data['kakao_ids'] = json.loads(data['kakao_ids'])
    data['kakao_id'] = next(iter(data['kakao_ids']), None)  # 이전 응답 호환용 대표 ID
    return Parking(**data)


class SqliteRepo:
    def __init__(self, db_path: str | Path):
        path = Path(db_path).resolve()
        if not path.exists():
            raise FileNotFoundError(
                f"DB 파일이 없습니다: {path}\n"
                "backend에서 cli.py seed-demo로 새 스키마 DB를 준비하세요."
            )
        self._uri = f"{path.as_uri()}?mode=ro"

    def _connect(self) -> sqlite3.Connection:
        con = sqlite3.connect(self._uri, uri=True)
        con.row_factory = sqlite3.Row
        return con

    # ── 동기 구현 (to_thread 로 호출) ──
    def _query_parkings(self, where: str, params: list) -> list[Parking]:
        with closing(self._connect()) as con:
            rows = con.execute(
                f"SELECT {PARKING_COLS} FROM parking {where}", params  # where 는 코드 내부 고정 문자열
            ).fetchall()
        return [_row_to_parking(r) for r in rows]

    def _by_kakao_ids(self, ids: list[str]) -> list[Parking]:
        requested = set(ids)
        return [p for p in self._query_parkings("ORDER BY parking_id", [])
                if requested.intersection(p.kakao_ids)]

    def _by_ids(self, ids: list[int]) -> list[Parking]:
        found: dict[int, Parking] = {}
        for part in _chunks(ids):
            marks = ",".join("?" * len(part))
            for p in self._query_parkings(f"WHERE parking_id IN ({marks})", list(part)):
                found[p.parking_id] = p
        return [found[i] for i in dict.fromkeys(ids) if i in found]  # 요청 순서 유지

    def _list(self, limit: int, offset: int) -> list[Parking]:
        return self._query_parkings("ORDER BY parking_id LIMIT ? OFFSET ?", [limit, offset])

    def _flood(self, ids: list[int]) -> dict[int, list[FloodRecord]]:
        out = {i: [] for i in ids}
        for p in self._by_ids(ids):
            out[p.parking_id] = [FloodRecord(kind="urban_scenario", return_period_years=y,
                depth_m=getattr(p, f"flood_depth_{y}y_m")) for y in (30,50,80,100,500)
                if getattr(p, f"flood_depth_{y}y_m") is not None]
        return out

    # ── ParkingRepo 인터페이스 ──
    async def get_by_kakao_ids(self, kakao_ids: list[str]) -> list[Parking]:
        if not kakao_ids:
            return []
        return await asyncio.to_thread(self._by_kakao_ids, kakao_ids)

    async def get_many(self, parking_ids: list[int]) -> list[Parking]:
        if not parking_ids:
            return []
        return await asyncio.to_thread(self._by_ids, parking_ids)

    async def list_all(self, limit: int, offset: int) -> list[Parking]:
        return await asyncio.to_thread(self._list, limit, offset)

    async def get_flood_records(self, parking_ids: list[int]) -> dict[int, list[FloodRecord]]:
        if not parking_ids:
            return {}
        return await asyncio.to_thread(self._flood, parking_ids)
