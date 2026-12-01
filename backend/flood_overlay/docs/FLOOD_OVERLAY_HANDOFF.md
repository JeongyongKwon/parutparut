# 침수지도 GeoJSON과 지도 연결 안내

이 자료는 기존 `backend/지도/`의 SHP ZIP을 WGS84 GeoJSON으로 변환하고, 지도 화면 범위에 맞는 폴리곤을 조회하는 독립 모듈을 제공한다. **현재 API에 엔드포인트를 등록하거나 프론트엔드 지도에 연결한 상태는 아니다.** `backend/api/**`, `frontend/**`, 주차장 DB·CSV와 기존 위험 판정 코드는 수정하지 않았다.

**기본 표시는 전체 침수영역 통합이다.** 종류·빈도·수심 코드·구에 관계없이 보유 43개 전체 해상도 레이어의 실제 합집합을 만들어 중복되는 내부 경계를 제거했다. 기본 라벨은 **“침수예상 영역(전체 시나리오 통합)”**이며, 현재 강우에서 실제로 침수된 범위를 뜻하지 않는다. 개별 지도의 조회도 유지한다.

| 요청 | 동작 |
| --- | --- |
| bbox만 전달 / `mode=auto`이고 레이어 필터 없음 | 전체 통합 영역을 우선 반환 |
| `mode=merged` | 전체 통합 영역. 종류·빈도·구 필터와 함께 보내면 422 |
| `mode=auto`이고 종류·빈도·구 중 하나 이상 지정 | 지정한 개별 레이어 조회 |
| `mode=layers` | 개별 레이어 조회. 필터가 없으면 43개를 각각 반환 |

## 팀원이 받으면 먼저 할 일

1. 전달 ZIP을 프로젝트 루트에 풀어 `backend/flood_overlay/`, `backend/data/flood_overlay_data/`, `backend/docs/`를 같은 위치에 둔다. 기존 `backend/api`를 덮어쓸 파일은 포함하지 않는다.
2. 아래 CLI로 실제 GeoJSON 출력이 생성되는지 확인한다. **조회에는 GIS 패키지 설치가 필요 없다.**
3. API 담당자가 참고 라우터를 검토하여 자신의 브랜치에 등록한다. 프론트 담당자는 새 API에서 GeoJSON을 받아 Kakao Polygon으로 그린다.

```powershell
cd backend
python -m flood_overlay query --bbox 126.97 37.25 127.03 37.31 --output flood_merged_page.geojson
# 개별 지도는 필요할 때 선택한다.
python -m flood_overlay query --bbox 126.97 37.25 127.03 37.31 --mode layers --flood-type urban --return-period 100 --limit 1000 --output flood_page.geojson
python -m flood_overlay catalog
```

`--output`은 응답 **한 페이지**다. `meta.next_offset`이 정수라면 같은 조건에 `--offset 그정수`를 넣어 다음 페이지를 조회한다. 완료는 `next_offset: null`이다. 첫 페이지만 받아 전체 데이터라고 처리하면 안 된다.

## 전달 파일과 역할

| 경로 | 역할 |
| --- | --- |
| `flood_overlay/build.py` | SHP ZIP 변환, 좌표계 변환·검증, 지도용 단순화, 공간 색인 생성. 오프라인 작업용 |
| `flood_overlay/merged.py` | 보유 전체 해상도 지도 43개의 실제 합집합 생성 및 통합 표시용 단순화 |
| `flood_overlay/service.py` | `FloodOverlayStore.catalog()` / `.query()`를 제공. Python 표준 라이브러리만 사용하며 읽기 전용 |
| `flood_overlay/__main__.py` | 변환·카탈로그·GeoJSON 조회 CLI |
| `data/flood_overlay_data/full/*.geojson` | 단순화하지 않은 전체 해상도. 원본 속성 보존, 필요한 도형 유효성 보정은 카탈로그에 기록 |
| `data/flood_overlay_data/display/*.geojson` | 2m 허용오차로 단순화한 지도 표시용. 떨어진 폴리곤을 개별 Feature로 나눔 |
| `data/flood_overlay_data/merged/full.geojson` | 전체 시나리오의 합집합. 서로 겹치는 부분의 내부 경계를 제거한 영역 |
| `data/flood_overlay_data/merged/display.geojson` | 기본 표시용 통합 영역. 떨어진 섬은 별도 Polygon, 구멍은 해당 Polygon에 보존 |
| `*.geojson.gz` | 같은 GeoJSON의 gzip 압축본. 직접 정적 제공할 때만 적절한 Content-Encoding과 함께 사용 |
| `data/flood_overlay_data/overlay.sqlite` | 표시용 공간 색인과 압축된 Feature JSON. **주차장 DB와 별도**이며 API 조회에 필요 |
| `data/flood_overlay_data/catalog.json` | 실제 보유 레이어·빈도·원본·빈 레코드·변환 통계·파일 해시·버전 |
| `data/flood_overlay_data/BUILD_REPORT.json` | 변환 결과 총계 |
| `data/flood_overlay_data/VERIFICATION.json` | 실데이터 검증 결과 |
| `data/flood_overlay_data/READER_COMPARISON.json` | SHP 구멍 읽기 방식 보완 전후 범위 대조 결과 |
| `data/flood_overlay_data/QUERY_VERIFICATION.json` | GIS 의존성 없이 실제 데이터 페이지 조회·버전·누락/중복 확인 |
| `data/flood_overlay_data/PARKING_DIAGNOSTIC.json` | 기존 DB 불일치 2건을 원본 SHP로 재확인한 읽기 전용 결과 |
| `data/flood_overlay_data/DELIVERY_REPORT.json` | 테스트·파일 보호 확인을 포함한 전달 결과 |
| `data/flood_overlay_data/build_state/` | 재실행 시 완료한 레이어를 재사용하는 체크포인트. API 배포에는 생략 가능 |
| `flood_overlay/examples/fastapi_router.py` | **미등록 참고 코드**. API 담당자가 자신의 코드에 반영할 파일 |
| `flood_overlay/examples/kakao_overlay.mjs` | 좌표 순서·구멍·여러 페이지 처리를 보여주는 프론트 참고 코드 |
| `docs/flood_overlay_examples/` | 실제 데이터로 생성한 요청·응답 예시 |

## 종류·빈도·지역 범위

| flood_type | 의미 | 원본에서 보유한 빈도 | 보유 지역 |
| --- | --- | --- | --- |
| `urban` | 도시침수 | 30·50·80·100·500년 | 장안·권선·팔달·영통구 |
| `local_river` | 지방하천 | 50·80·100·200·500년 | 장안·권선·팔달·영통구 |
| `national_river` | 국가하천 | 100·200·500년 | 권선구 |

총 43개 원본 SHP 레이어다. 도시침수 200년, 지방하천 30년, 권선구 이외 국가하천 등의 원본은 현재 보유 자료에 없다. 없는 지도를 보간하거나 다른 빈도로 대체하지 않는다. `catalog.coverage.status=not_provided`는 자료 미제공이며, 침수 위험이 없다는 뜻이 아니다. 모델 시나리오별 범위이므로 2020년·2022년 실제 발생 영역이나 현재 침수 관측값으로 설명해서도 안 된다.

구 코드는 장안 `41111`, 권선 `41113`, 팔달 `41115`, 영통 `41117`이다. 자료는 보유한 **구 전체 원본 범위**이며, 기존 36개 테스트 행정동이나 주차장 주변만 잘라낸 데이터가 아니다. 실제 화면 범위는 bbox로 제한한다. 원본 속성에는 도시침수 강우 지속시간 1·2·3시간 구분이 없어서 `rain_duration_hours=null`로 기록한다.

## 좌표·속성과 출력

GeoJSON 좌표는 `[경도, 위도]`다. Kakao Maps는 `new kakao.maps.LatLng(위도, 경도)`를 쓰므로 순서를 바꾼다. 원본 `.prj`에서 좌표계를 읽어 변환하며, 보유 자료는 EPSG:5186이다. GeoJSON에는 과거 형식의 `crs` 필드를 넣지 않는다.

| Feature 필드 | 의미 |
| --- | --- |
| `id` | 개별 레이어는 `종류_구코드_빈도:r원본레코드:p부분폴리곤`, 통합 영역은 `all_flood_areas:display:p번호`. 동일 데이터 버전에서 안정적 |
| `geometry` | 표시용은 Polygon. full은 Polygon 또는 MultiPolygon. 내부 구멍도 보존 |
| `bbox` | 해당 Feature 전체 도형의 `[서, 남, 동, 북]` 범위 |
| `properties.layer_id` | 예: `urban_41115_100` |
| `properties.flood_type` | 통합 영역은 `merged`, 개별 레이어는 `urban` / `local_river` / `national_river` |
| `properties.return_period_years` | 빈도 정수. 예: `100` |
| `properties.district_code` | 원본 시군구 코드 문자열 |
| `properties.depth_code` | `SEG_CODE` 원문. N330~N334 등의 수심 구분 코드. 이 작업에서 수심 수치를 추정하지 않음 |
| `properties.source_record` | 원본 레코드 순서, 1부터 시작 |
| `properties.source_attributes` | `SEG_CODE`, `FLDLV_FREQ`, `SGG_CD` 원본 값 그대로 |

`query()`는 JSON 직렬화 가능한 dict를 반환한다. GeoJSON FeatureCollection에 다음 추가 필드가 들어간다.

통합 Feature에는 `view_mode=merged`, `label`, `source_layer_count`가 들어가며, 개별 지도에만 의미가 있는 빈도·구·수심 코드는 넣지 않는다. 개별 레이어의 원본 속성은 기존대로 보존한다.

```json
{
  "type": "FeatureCollection",
  "features": [],
  "numberMatched": 0,
  "numberReturned": 0,
  "meta": {
    "schema_version": "1.1",
    "dataset_version": "catalog.json에 기록된 실제 버전",
    "purpose": "map_display_only",
    "coordinate_order": "longitude,latitude",
    "bbox_filter": [126.97, 37.25, 127.03, 37.31],
    "spatial_filter": "bbox_intersection",
    "view_mode": "merged",
    "label": "침수예상 영역(전체 시나리오 통합)",
    "source_layer_count": 43,
    "selected_layer_ids": ["all_flood_areas"],
    "offset": 0,
    "next_offset": null,
    "has_more": false,
    "page_reason": null
  }
}
```

위 JSON은 **형식 설명용 빈 응답**이다. 실제 좌표와 건수는 함께 제공한 예시 파일을 참고한다. 요청 범위와 도형 bbox가 겹치는 Feature 전체를 반환하며 도형 자체를 화면 경계로 자르지는 않는다. 도형의 bbox만 겹치고 실제 면적은 화면 밖일 수도 있다. 실제 화면의 잘림 처리는 지도 SDK가 한다. bbox가 구멍 안에 있어도 도형 외곽 bbox가 겹치면 반환될 수 있다.

`numberMatched`는 bbox·속성 조건에 맞은 전체 Feature 수, `numberReturned`는 현재 페이지 수다. 기본 페이지 한도는 2,000개·JSON 5MiB, `limit` 최대 10,000개다. 개수 또는 바이트 한도에 닿으면 `has_more=true`와 `next_offset`을 제공한다. 단일 폴리곤이 바이트 한도를 초과하면 예외를 내고 누락시키지 않는다. `OverlayTooLargeError`는 API에서 413, 잘못된 입력 `OverlayQueryError`는 422로 매핑한다.

`selected_layer_ids=[]`이면 선택 조건에 대응하는 원본 레이어가 없다는 뜻이다. 레이어는 있지만 화면에 해당 도형이 없는 경우에는 목록에 레이어 ID가 있고 `features=[]`다. 이 두 경우를 UI에서 구분한다. 모든 페이지는 같은 bbox·종류·빈도·데이터 버전으로 받아야 한다. 버전이 바뀌면 누적 결과를 버리고 처음부터 다시 요청한다.

## API 담당자의 연결 작업

권장 엔드포인트는 아래 두 개다. **아직 존재하지 않으며 담당자가 등록해야 한다.**

| 경로 | 입력 / 출력 |
| --- | --- |
| `GET /api/flood-overlays/catalog` | 보유 레이어, 종류·빈도 선택지, 자료 없는 조합, 버전 반환 |
| `GET /api/flood-overlays/geojson` | 필수 `bbox=서,남,동,북`, 선택 `mode`, `flood_type`, `return_period`, `district_code`, `limit`, `offset`. 기본은 통합 영역 FeatureCollection |

예정 요청 예:

```text
GET /api/flood-overlays/geojson?bbox=126.97,37.25,127.03,37.31&mode=merged&limit=1000&offset=0
```

여러 종류·빈도·구는 같은 키를 반복한다. 예: `flood_type=urban&flood_type=local_river`. 모든 종류가 모든 빈도를 가지는 것은 아니므로, 프론트에서 조합을 구성하기 전에 catalog를 확인한다.

1. 참고 파일 `flood_overlay/examples/fastapi_router.py`를 `api/app/api/flood_overlays.py`로 복사하여 검토한다. 기존 `resolve_backend_path()`를 사용하므로 배포 경로 설정과 맞는다. 기존 추천 모듈과 동일하게 백엔드 경로를 import 경로에 추가한다.
2. `api/app/main.py`에서 `from app.api import flood_overlays`와 `app.include_router(flood_overlays.router)`를 추가한다.
3. **현재 앱은 끝에서 `app.mount("/", mcp.streamable_http_app())`를 실행한다. 새 `include_router`는 반드시 이 루트 mount보다 앞에 둔다.** 뒤에 두면 MCP mount에 가려 새 경로가 정상 동작하지 않을 수 있다.
4. 프론트가 사용하는 오리진을 기존 CORS 설정에 포함하고, 가능하면 HTTP gzip 압축을 켠다. 예를 들어 앱 구성에서 Starlette `GZipMiddleware`를 사용할 수 있다. `.gz` 파일을 JSON으로 직접 파싱하면 안 된다.
5. 프로세스마다 `FloodOverlayStore`를 한 번 생성하고 재사용한다. 조회 함수는 동기 함수이므로 FastAPI의 `def` 라우트 또는 `asyncio.to_thread()`에서 호출한다.
6. 데이터 갱신은 별도 디렉터리에서 완성한 후 배포하고 프로세스를 재시작한다. 실행 중인 서비스가 읽는 폴더에서 변환기를 돌리지 않는다. catalog와 색인은 같은 버전을 한 번에 배포한다.

Python 직접 호출:

```python
from flood_overlay import FloodOverlayStore

store = FloodOverlayStore()  # 기본: backend/data/flood_overlay_data
page = store.query(
    bbox=[126.97, 37.25, 127.03, 37.31],
    limit=1000, offset=0,  # 별도 선택이 없으면 통합 영역
)
# page를 application/geo+json으로 직렬화하여 반환한다.
# 개별 지도: store.query(bbox=..., flood_types=['urban'], return_periods=[100])
```

최소 API 배포 파일은 `flood_overlay/__init__.py`, `service.py`, `data/flood_overlay_data/catalog.json`, `overlay.sqlite`다. full·display GeoJSON 파일은 변환 결과를 직접 전달하거나 정적으로 제공할 때 사용한다. 조회 API는 색인 안의 표시용 JSON을 읽으므로 전체 해상도 파일을 메모리에 올리지 않는다. 주차장 DB나 추천 응답을 변경할 필요는 없다. 색인 파일은 반드시 배포 파일에 포함한다(`data/flood_overlay_data/.gitignore`에 예외 포함).

색인에는 Feature를 개별 zlib 압축 BLOB으로 저장하며 조회 모듈이 필요한 도형만 풀어 반환한다. 응답 자체는 일반 GeoJSON이다. 서버리스 배포에서는 전달 ZIP 전체나 `full/`, `display/`, 원본 지도·변환 도구를 함수 번들에 전부 포함하지 말고, 위 최소 파일과 참고 라우터만 포함하여 배포 크기를 확인한다.

## 프론트 담당자의 연결 작업

1. 첫 화면은 종류·빈도를 보내지 않고 기본 통합 영역을 단일 색상으로 표시한다. `catalog.default_view=merged`, `meta.view_mode=merged`로 확인한다. 종류·빈도 선택은 추가 보기 기능으로 제공하며, 선택한 경우 `mode=layers`와 필터를 보낸다. 통합 영역 라벨에는 전체 시나리오를 합쳤음을 표시한다.
2. 지도 `idle` 이벤트에서 `map.getBounds()`를 읽어 `[sw.getLng(), sw.getLat(), ne.getLng(), ne.getLat()]`를 전송한다. 요청은 200~300ms 정도 지연 처리하고 이전 요청은 AbortController로 취소한다.
3. `next_offset`이 null일 때까지 페이지를 받아 모든 Feature를 합친다. 화면당 과도한 도형이 있으면 확대 안내를 표시한다. 참고 코드에는 8,000개 상한 예시가 있으며, 상한에서 잘린 영역을 전체 범위처럼 그리지 않고 오류를 낸다.
4. 참고 `kakao_overlay.mjs`의 `drawFloodFeatures()`처럼 Polygon의 모든 ring을 넘긴다. MultiPolygon은 Polygon별로 나눈다. 첫 ring만 사용하면 침수 영역 내부의 비침수 구멍까지 칠해진다.
5. 새로운 응답의 렌더링이 준비되면 기존 Polygon은 `setMap(null)`로 제거하고 교체한다. 지도 이동 중 옛 요청이 늦게 완료되어 새 화면을 덮어쓰지 않도록 요청 번호 또는 취소 신호를 확인한다. 컴포넌트 해제 시 이벤트·타이머·요청·Polygon을 정리한다.
6. 기본 범례는 “침수예상 영역(전체 시나리오 통합)”이다. 개별 선택 시에만 종류·빈도를 표시한다. 표시 오차가 있는 데이터로 주차장 제외 여부를 프론트에서 재판정하지 않는다.

```javascript
const sw = map.getBounds().getSouthWest();
const ne = map.getBounds().getNorthEast();
const collection = await fetchFloodFeatures({
  endpoint: `${API_BASE}/api/flood-overlays/geojson`,
  bounds: [sw.getLng(), sw.getLat(), ne.getLng(), ne.getLat()],
  signal: controller.signal,  // 기본 통합 영역. 개별 선택 시 floodType/returnPeriod 추가
});
const removePolygons = drawFloodFeatures({ kakao, map, collection });
// 교체 또는 컴포넌트 해제 시 removePolygons() 호출
```

## 변환 재실행과 확인

변환에만 별도 GIS 의존성이 필요하다. 현재 API requirements는 변경하지 않았다.

```powershell
cd backend
python -m pip install -r flood_overlay/requirements-build.txt
# 기본 원본 경로: backend/지도, 기본 결과: backend/data/flood_overlay_data
python -m flood_overlay --data-dir data/flood_overlay_data_next build --tolerance-m 2
python -m unittest discover -s tests -p test_flood_overlay.py -v
```

원본 ZIP의 해시·설정·라이브러리 버전과 완료 파일 해시가 같으면 변환을 재사용한다. 이미지 ZIP 3개는 벡터 변환 대상에서 제외한다. SHP의 NULL 도형은 범위를 만들 수 없으므로 GeoJSON Feature로 만들지 않고 속성과 함께 catalog에 기록한다. 원본 도형이 유효하지 않을 때만 make_valid로 보정하고 보정 이유를 기록한다. 좌표 변환 중 접하는 경계에 수치적인 교차가 생긴 경우에도 원본 좌표계로 되돌려 면적 변화가 미소한지 검사한 후 보정 내역을 기록한다.

일부 원본의 거의 일직선인 내부 구멍에서 일반 SHP 읽기 도구가 내부 점을 찾지 못하는 문제가 있어, SHP의 ring 방향과 전체 구멍 포함 관계를 이용해 외곽선·구멍을 조립한다. 중첩된 섬이 있으면 구멍 전체를 포함하는 가장 작은 외곽선에 연결한다. 경계의 수치 오차 보정이나 고립된 구멍 복구가 발생하면 `ring_assembly_warnings`에 남기며, 원본 분류 코드는 유지한다.

단순화는 원본의 미터 좌표계에서 2m로 수행하고 각 Polygon의 구멍을 보존한다. 단순화한 매우 얇은 조각이 WGS84 변환에서 선으로 붕괴하지만 원래 면적이 있는 경우에는 단순화하지 않은 원래 조각으로 되돌려 보존하고 `simplification_fallbacks`에 기록한다. WGS84로 변환 후 표시용 좌표는 기본 소수점 7자리로 줄이며, 반올림으로 도형이 무효화되면 해당 폴리곤은 반올림 전 좌표를 사용한다. 이 값은 변환 정밀도를 뜻하며 원본 자료의 측량 정확도 보장은 아니다. 서로 다른 폴리곤·수심 등급의 공유 경계까지 공동 단순화한 것은 아니므로 작은 겹침·틈이 생길 수 있다.

지도용에는 작은 독립 영역을 크기 기준으로 임의 삭제하지 않았다. 예외적으로 원본 꼭짓점 차이가 부동소수점 수준이어서 WGS84 변환 시 선으로 붕괴하는 도형은 원본 면적이 0.000001㎡ 이하인지 확인하고 `numerical_degeneracies`에 기록한다. 이 항목은 표시할 면적을 갖는 일반 작은 폴리곤과 구분한다. 단순화해도 남는 작은 폴리곤이 많으므로 파일을 통째로 내려받아 전부 그리는 방식보다 bbox 조회·페이지 처리·gzip을 사용한다. 더 넓은 지역이나 동시 접속이 늘면 벡터 타일 등 별도 최적화를 검토할 수 있다.

연결 후 담당자가 확인할 항목: 새 API 200 응답·좌표 위치, 종류/빈도 변경, 지도 이동 시 재조회, 구멍 표시, 페이지 끝까지 처리, 중복 Polygon 제거, 자료 없는 조합, 빈 범위, 잘못된 bbox의 422, 큰 단일 도형의 413, CORS·압축·실제 배포에서 색인 포함 여부. **이 자료의 검증은 오프라인 모듈과 데이터에 대한 것이며, 아직 연결하지 않은 API·실제 Kakao 지도 표시·배포까지 검증한 것은 아니다.**

면적 변화 검사의 수치 안정화를 위해 일부 검사용 연산은 미터 좌표에서 0.000001m 정밀도 격자를 사용한다. 이 설정은 검사용 연산에 적용된다.

통합 레이어는 개별 표시용 지도를 겹쳐 그린 결과가 아니라 **전체 해상도 레이어의 기하학적 합집합**이다. 합집합 연산은 WGS84에서 소수점 8자리 격자(수원에서 약 1mm 수준)를 사용해 수치 오차를 안정화한다. 이후 EPSG:5186 미터 좌표로 옮겨 전체 통합 도형을 2m 허용오차로 단순화한다. 통합 레이어는 소수점 7자리 반올림을 적용하지 않으며, 외곽선·구멍 방향과 도형 유효성을 최종 확인한다. 개별 레이어의 종류·빈도·수심 정보는 통합 Feature에 배정하지 않고 원본 레이어에 유지한다. 통합 지도에서는 원본 경계가 사라지며 내부 빈 공간은 다른 시나리오에도 포함되지 않았을 때만 구멍으로 남는다.

최종 좌표 반올림 후 매우 얇은 폴리곤의 방향이 바뀔 수 있어, 직렬화 직전에 외곽선은 반시계 방향·내부 구멍은 시계 방향으로 정규화한다. 전체 파일의 유효성·방향 검사를 별도로 수행했다. 재검증은 `python -m flood_overlay.verify --parking-db data/DB_real.db`로 실행한다.

## 기존 DB 대조 결과

주차장 164개에 대해 보유 조합 1,718개를 대조한 결과 2건이 기존 DB와 달랐다. 원본 미터 좌표계의 SHP에서도 동일하게 영역 밖으로 확인했다. 아래는 지도 표시용 단순화에 의한 차이가 아니다.

| parking_id | 이름 | 지도 | 기존 DB | 원본 SHP / 전체 해상도 | 원본 경계와 거리 |
| --- | --- | --- | --- | --- | --- |
| 139 | 대유평공원 주차장 | 지방하천 500년 | 1 | 0 / 0 | 약 1.23m |
| 80 | 매탄프라자 주차장 | 지방하천 500년 | 1 | 0 / 0 | 약 15.08m |

좌표·시설 범위·기존 보정 근거를 별도로 검토할 사항으로 남겼다. 이번 작업에서는 DB·CSV와 위험 판정 로직을 유지했으며, GeoJSON을 기존 판정과 같게 만들기 위해 영역을 수정하지 않았다. 자세한 좌표·레이어·원본 파일은 `PARKING_DIAGNOSTIC.json`, 전체 결과는 `FLOOD_OVERLAY_DELIVERY.md`에 있다.

## 구현 시 확인한 공식 문서

- [GeoJSON RFC 7946](https://datatracker.ietf.org/doc/html/rfc7946): WGS84 좌표 순서, Polygon ring 규칙.
- [Shapely simplify](https://shapely.readthedocs.io/en/stable/reference/shapely.simplify.html): 미터 좌표계에서 `preserve_topology=True` 사용.
- [Kakao 구멍난 다각형 예제](https://apis.map.kakao.com/web/sample/donut/): 외곽선과 내부 구멍을 좌표 배열의 배열로 전달하는 방식.

