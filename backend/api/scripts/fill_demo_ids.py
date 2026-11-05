"""demo_parking.csv 의 가짜 카카오 ID·빈 좌표·빈 기상청 격자를 실제 값으로 채운다.

사용:  python -m scripts.fill_demo_ids --in 입력.csv --out 출력.csv
- 원본은 건드리지 않고 --out 으로 새 파일을 만든다.
- 바꾸는 열: kakao_ids, latitude, longitude, kma_nx, kma_ny  (나머지 열은 그대로)
- 이름·좌표로 카카오 PK6(주차장) 검색 결과와 대조한다. 못 찾은 곳은 kakao_ids 를 [] 로 두고 보고서에 표시한다.
- 같은 시설이 카카오에 ID 두 개로 잡히면(30m 이내·이름 유사) kakao_ids 배열에 둘 다 넣는다.
- 키는 .env 에서 읽고 출력하지 않는다.
"""
import argparse
import csv
import difflib
import json
import re
import time

import httpx

from app.core.config import settings
from app.core.geo import haversine_m, to_kma_grid

CENTER = (37.2820, 127.0184)  # 행궁동 중심(검색 편향용)
KEYWORD_URL = "https://dapi.kakao.com/v2/local/search/keyword.json"
CATEGORY_URL = "https://dapi.kakao.com/v2/local/search/category.json"
# 이름이 영어/다르게 적힌 행은 여기에 검색어를 직접 적는다. {parking_id: "카카오 검색어"}
OVERRIDE_QUERY: dict[int, str] = {2: "연무대 주차장"}
ALIAS_DIST_M = 30
NAME_OK = 0.6


def norm(name: str) -> str:
    name = name.replace("[DEMO]", "")
    return re.sub(r"[\s,()·\-]|공영|민영|유료|주차장", "", name)


def sim(a: str, b: str) -> float:
    return difflib.SequenceMatcher(None, norm(a), norm(b)).ratio()


def kakao_get(client, url, params):
    r = client.get(url, params=params)
    if r.status_code != 200:
        raise SystemExit(f"카카오 오류 {r.status_code}: {r.text[:150]}")
    time.sleep(0.12)
    return r.json().get("documents", [])


def search_candidates(client, row, lat, lng, loose=False):
    """이름 키워드 검색 + (좌표 있으면) 주변 150m 카테고리 검색 결과를 합친다.
    loose=True 이면 PK6 필터 없이 이름·주소로 더 넓게 찾는다(주차장 카테고리로 분류되지 않은 곳용)."""
    pid = int(row["parking_id"])
    query = OVERRIDE_QUERY.get(pid) or norm(row["name"]) + " 주차장"
    docs = {}
    if loose:
        for q in ("수원 " + query, row.get("address") or ""):
            if not q.strip():
                continue
            for d in kakao_get(client, KEYWORD_URL, {
                "query": q, "size": 15, "x": CENTER[1], "y": CENTER[0], "radius": 5000,
            }):
                if d.get("category_group_code") == "PK6" or "주차" in d["place_name"]:
                    docs[d["id"]] = d
        return list(docs.values())
    for d in kakao_get(client, KEYWORD_URL, {
        "query": "수원 " + query, "category_group_code": "PK6", "size": 15,
        "x": CENTER[1], "y": CENTER[0], "radius": 5000,
    }):
        docs[d["id"]] = d
    if lat is not None:
        for d in kakao_get(client, CATEGORY_URL, {
            "category_group_code": "PK6", "x": lng, "y": lat, "radius": 150,
            "sort": "distance", "size": 15,
        }):
            docs[d["id"]] = d
    return list(docs.values())


def pick(row, docs, lat, lng):
    """(대표 문서, 별칭 문서들, 근거 문자열) 또는 (None, [], 사유)."""
    scored = []
    for d in docs:
        dl, dg = float(d["y"]), float(d["x"])
        s = sim(row["name"], d["place_name"])
        dist = haversine_m(lat, lng, dl, dg) if lat is not None else None
        if lat is not None and dist > 300:
            continue
        scored.append((s, dist, d))
    if not scored:
        return None, [], "후보 없음"
    named = [t for t in scored if t[0] >= NAME_OK]
    if named:
        named.sort(key=lambda t: (-t[0], t[1] if t[1] is not None else 0))
        s, dist, best = named[0]
        basis = f"이름 유사 {s:.2f}" + (f", {dist:.0f}m" if dist is not None else "")
    elif lat is not None:
        near = sorted([t for t in scored if t[1] <= 40], key=lambda t: t[1])
        if not near:
            return None, [], "이름 불일치, 40m 이내 후보 없음"
        s, dist, best = near[0]
        basis = f"⚠ 근접({dist:.0f}m) 기준: 카카오 이름 '{best['place_name']}'"
    else:
        return None, [], "이름 불일치(좌표 없음)"
    bl, bg = float(best["y"]), float(best["x"])
    aliases = [
        d for s2, _, d in scored
        if d["id"] != best["id"] and s2 >= NAME_OK
        and haversine_m(bl, bg, float(d["y"]), float(d["x"])) <= ALIAS_DIST_M
    ]
    return best, aliases, basis


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="src", required=True)
    ap.add_argument("--out", dest="dst", required=True)
    args = ap.parse_args()
    key = settings.kakao_rest_api_key.strip()
    if not key:
        raise SystemExit("KAKAO_REST_API_KEY 가 .env 에 없습니다.")

    with open(args.src, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        fields = reader.fieldnames
        rows = list(reader)

    report, unmatched = [], []
    with httpx.Client(timeout=5.0, headers={"Authorization": f"KakaoAK {key}"}) as client:
        for row in rows:
            lat = float(row["latitude"]) if row.get("latitude") else None
            lng = float(row["longitude"]) if row.get("longitude") else None
            docs = search_candidates(client, row, lat, lng)
            best, aliases, basis = pick(row, docs, lat, lng)
            if best is None:  # 못 찾으면 PK6 필터 없이 한 번 더
                best, aliases, basis = pick(row, search_candidates(client, row, lat, lng, loose=True), lat, lng)
                if best is not None:
                    basis += " (PK6 밖 검색)"
            pid = row["parking_id"]
            if best is None:
                row["kakao_ids"] = "[]"
                unmatched.append(f"{pid} {row['name']} ({basis})")
                continue
            ids = [best["id"]] + [a["id"] for a in aliases]
            row["kakao_ids"] = json.dumps(ids, ensure_ascii=False)
            if lat is None:
                row["latitude"], row["longitude"] = best["y"], best["x"]
                lat, lng = float(best["y"]), float(best["x"])
            nx, ny = to_kma_grid(lat, lng)
            note = ""
            if not row.get("kma_nx"):
                row["kma_nx"], row["kma_ny"] = str(nx), str(ny)
            elif (int(row["kma_nx"]), int(row["kma_ny"])) != (nx, ny):
                note = f" | 격자 불일치: CSV {row['kma_nx']},{row['kma_ny']} / 계산 {nx},{ny}"
            report.append(f"{pid:>3} {row['name'][:22]:<22} → {best['place_name']} {ids} [{basis}]{note}")

    with open(args.dst, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

    print("\n".join(report))
    print(f"\n매칭 {len(report)}곳 / 못 찾음 {len(unmatched)}곳")
    for u in unmatched:
        print("  못 찾음:", u)
    print("\n⚠ 표시와 '격자 불일치' 줄은 사람이 확인하세요. 출력 파일:", args.dst)


if __name__ == "__main__":
    main()
