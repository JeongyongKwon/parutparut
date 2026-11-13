"""개발용 샘플 SQLite 생성 (BE 분 스키마 형태: parking, flood_record).

  data/parkings_source.json (전국주차장정보표준데이터에서 추린 13곳)
  + 카카오 PK6 검색 결과(이름·좌표로 매칭해 kakao_id 부여)
  → data/sample.db

프로젝트 루트에서 실행 (USE_MOCK_KAKAO=false 여야 실제 카카오로 매칭된다):
    python -m scripts.build_sample_db
    python -m scripts.build_sample_db --demo-flood   # 테스트용 가짜 침수 레코드 추가

매칭 실패 항목은 data/kakao_id_overrides.json 에 {"원본ID": "카카오ID"} 로 직접 지정하면 다음 실행부터 반영된다.
"""
import argparse
import asyncio
import difflib
import json
import math
import re
import sqlite3
from pathlib import Path

import httpx

from app.clients.kakao_local import KakaoError, KakaoPlace, search_pk6

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "data" / "parkings_source.json"
OVERRIDES = ROOT / "data" / "kakao_id_overrides.json"
DB_PATH = ROOT / "data" / "sample.db"

CENTER = (37.2819, 127.0143)  # 화성행궁 근처 (위도, 경도)
RADIUS_M = 2000
MAX_MATCH_DIST_M = 100

# ⚠️ BE 분 스키마 기준. flood_record 는 아직 미확정이라 임시 형태다.
SCHEMA = """
CREATE TABLE parking (
    parking_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    kakao_id     TEXT UNIQUE,
    name         TEXT NOT NULL,
    address      TEXT,
    latitude     REAL NOT NULL,
    longitude    REAL NOT NULL,
    fee_per_hour INTEGER,
    capacity     INTEGER,
    facility_type TEXT NOT NULL DEFAULT 'unknown',
    kma_nx       INTEGER,
    kma_ny       INTEGER
);
CREATE TABLE flood_record (
    flood_id            INTEGER PRIMARY KEY AUTOINCREMENT,
    parking_id          INTEGER NOT NULL REFERENCES parking(parking_id),
    kind                TEXT,
    return_period_years INTEGER,
    duration_min        INTEGER,
    event_year          INTEGER,
    depth_m             REAL,
    risk_grade          TEXT
);
CREATE INDEX idx_flood_parking ON flood_record(parking_id);
"""


def haversine_m(lat1, lng1, lat2, lng2) -> float:
    r, p = 6371000.0, math.pi / 180
    dlat, dlng = (lat2 - lat1) * p, (lng2 - lng1) * p
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1 * p) * math.cos(lat2 * p) * math.sin(dlng / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def to_kma_grid(lat: float, lon: float) -> tuple[int, int]:
    """위경도 → 기상청 격자(nx, ny). 기상청 공개 변환식(Lambert) 기반."""
    RE, GRID, SLAT1, SLAT2, OLON, OLAT, XO, YO = 6371.00877, 5.0, 30.0, 60.0, 126.0, 38.0, 43, 136
    d = math.pi / 180
    re = RE / GRID
    s1, s2, olon, olat = SLAT1 * d, SLAT2 * d, OLON * d, OLAT * d
    sn = math.tan(math.pi * 0.25 + s2 * 0.5) / math.tan(math.pi * 0.25 + s1 * 0.5)
    sn = math.log(math.cos(s1) / math.cos(s2)) / math.log(sn)
    sf = math.tan(math.pi * 0.25 + s1 * 0.5)
    sf = math.pow(sf, sn) * math.cos(s1) / sn
    ro = math.tan(math.pi * 0.25 + olat * 0.5)
    ro = re * sf / math.pow(ro, sn)
    ra = math.tan(math.pi * 0.25 + lat * d * 0.5)
    ra = re * sf / math.pow(ra, sn)
    theta = lon * d - olon
    if theta > math.pi:
        theta -= 2 * math.pi
    if theta < -math.pi:
        theta += 2 * math.pi
    theta *= sn
    return (
        math.floor(ra * math.sin(theta) + XO + 0.5),
        math.floor(ro - ra * math.cos(theta) + YO + 0.5),
    )


def fee_per_hour(src: dict) -> int | None:
    """60분 주차 시 예상 요금(원). 요금 정보가 부족하면 None."""
    if src.get("isFree"):
        return 0
    f = src.get("fee") or {}
    base_min, base_fee, unit_min, unit_fee = (
        f.get("baseMin"), f.get("baseFee"), f.get("unitMin"), f.get("unitFee"),
    )
    if base_fee is None or base_min is None:
        return None
    if 60 <= base_min:
        return int(base_fee)
    if not unit_min or unit_fee is None:
        return int(base_fee)
    return int(base_fee + math.ceil((60 - base_min) / unit_min) * unit_fee)


def _norm(name: str) -> str:
    return re.sub(r"[\s,()·\-]|공영|주차장", "", name)


def match_kakao(lot: dict, places: list[KakaoPlace], used: set[str]):
    """원본 주차장 1곳과 가장 잘 맞는 카카오 장소를 찾는다. (place, 거리, 유사도) 또는 None."""
    best = None
    for p in places:
        if p.kakao_id in used:
            continue
        dist = haversine_m(lot["lat"], lot["lng"], p.lat, p.lng)
        if dist > MAX_MATCH_DIST_M:
            continue
        sim = difflib.SequenceMatcher(None, _norm(lot["name"]), _norm(p.name)).ratio()
        if sim < 0.5 and dist > 30:
            continue
        score = sim - dist / 1000
        if best is None or score > best[0]:
            best = (score, p, dist, sim)
    return None if best is None else best[1:]


def build_db(lots: list[dict], places: list[KakaoPlace], overrides: dict, demo_flood: bool):
    if DB_PATH.exists():
        DB_PATH.unlink()
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB_PATH)
    con.executescript(SCHEMA)

    used: set[str] = set()
    report = []
    parking_ids: list[int] = []
    for lot in lots:
        kakao_id = overrides.get(lot["id"])
        note = "수동 지정" if kakao_id else ""
        if not kakao_id:
            m = match_kakao(lot, places, used)
            if m:
                p, dist, sim = m
                kakao_id = p.kakao_id
                note = f"{p.name} (거리 {dist:.0f}m, 유사도 {sim:.2f})"
        if kakao_id:
            used.add(kakao_id)
        nx, ny = to_kma_grid(lot["lat"], lot["lng"])
        cur = con.execute(
            "INSERT INTO parking (kakao_id, name, address, latitude, longitude, "
            "fee_per_hour, capacity, facility_type, kma_nx, kma_ny) VALUES (?,?,?,?,?,?,?,?,?,?)",
            (kakao_id, lot["name"], lot.get("address"), lot["lat"], lot["lng"],
             fee_per_hour(lot), lot.get("capacity"), "unknown", nx, ny),
        )
        parking_ids.append(cur.lastrowid)
        report.append((lot["id"], lot["name"], kakao_id, note))

    if demo_flood and len(parking_ids) >= 2:
        # ⚠️ 테스트용 가짜 값. 실제 침수 자료가 아니다.
        demo = [
            (parking_ids[0], "DEMO(가짜)", 30, 60, None, 0.4, "high"),
            (parking_ids[0], "DEMO(가짜)", 100, 60, None, 1.2, "high"),
            (parking_ids[1], "DEMO(가짜)", 30, 60, None, 0.05, "low"),
        ]
        con.executemany(
            "INSERT INTO flood_record (parking_id, kind, return_period_years, duration_min, "
            "event_year, depth_m, risk_grade) VALUES (?,?,?,?,?,?,?)",
            demo,
        )
    con.commit()
    con.close()
    return report


async def fetch_places() -> list[KakaoPlace]:
    async with httpx.AsyncClient(timeout=5.0) as client:
        return await search_pk6(client, CENTER[0], CENTER[1], RADIUS_M, max_pages=10)


async def fetch_near_lots(lots: list[dict]) -> list[KakaoPlace]:
    """카카오 검색은 결과가 최대 45개라 중심에서 먼 곳이 빠진다.
    각 주차장 자기 좌표 주변 150m 를 따로 검색해 후보를 보충한다."""
    out: list[KakaoPlace] = []
    async with httpx.AsyncClient(timeout=5.0) as client:
        for lot in lots:
            out.extend(await search_pk6(client, lot["lat"], lot["lng"], 150, max_pages=3))
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--demo-flood", action="store_true", help="테스트용 가짜 침수 레코드 추가")
    args = ap.parse_args()

    lots = json.loads(SOURCE.read_text(encoding="utf-8"))
    overrides = json.loads(OVERRIDES.read_text(encoding="utf-8")) if OVERRIDES.exists() else {}
    try:
        places = asyncio.run(fetch_places())
    except KakaoError as e:
        print("카카오 호출 실패:", e)
        return
    print(f"카카오 PK6 반경 {RADIUS_M}m: {len(places)}개 (카카오 검색은 최대 45개)")

    # 1차 매칭에 실패할 곳만 골라 자기 좌표 주변을 추가 검색한다.
    used_probe: set[str] = set()
    unmatched = []
    for lot in lots:
        if lot["id"] in overrides:
            continue
        m = match_kakao(lot, places, used_probe)
        if m:
            used_probe.add(m[0].kakao_id)
        else:
            unmatched.append(lot)
    if unmatched:
        try:
            extra = asyncio.run(fetch_near_lots(unmatched))
        except KakaoError as e:
            print("추가 검색 실패:", e)
            extra = []
        have = {p.kakao_id for p in places}
        places = places + [p for p in extra if p.kakao_id not in have]
        print(f"1차 매칭 실패 {len(unmatched)}곳 주변 추가 검색 → 후보 {len(places)}개")

    report = build_db(lots, places, overrides, args.demo_flood)
    matched = [r for r in report if r[2]]
    print(f"\n매칭 {len(matched)}/{len(report)}  → {DB_PATH}")
    for oid, name, kid, note in report:
        print(f"  {'O' if kid else 'X'} {name:<14} {kid or '(매칭 실패)':<12} {note}")
    if len(matched) < len(report):
        print("\n매칭 실패 항목은 카카오맵에서 위치를 확인하고 data/kakao_id_overrides.json 에")
        print('{"원본ID": "카카오ID"} 형태로 적은 뒤 다시 실행하세요. 원본ID 는 아래와 같습니다.')
        for oid, name, kid, _ in report:
            if not kid:
                print(f"  {oid}  {name}")


if __name__ == "__main__":
    main()
