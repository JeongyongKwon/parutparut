# 침수지도 데이터 폴더 이름 변경

데이터 폴더 이름을 `backend/data/flood_overlay`에서 `backend/data/flood_overlay_data`로 변경했다. 코드 폴더인 `backend/flood_overlay`의 이름과 import·CLI 명령은 유지한다.

## 적용 순서

1. 기존 전체 ZIP을 사용하고 있다면 데이터 폴더만 `backend/data/flood_overlay_data`로 이름을 바꾼다. 이미 변경했다면 생략한다.
2. 경로 수정 ZIP을 프로젝트 최상위 폴더에 풀어 코드와 안내 문서를 교체한다. 지도 데이터 자체는 이 작은 ZIP에 포함하지 않았다.
3. API 라우터 참고 파일을 이미 프로젝트에 복사했다면, 그 복사본의 `FloodOverlayStore` 경로도 `backend_root / "data" / "flood_overlay_data"`로 변경한다.

변경된 코드 위치:

| 파일 | 변경 |
| --- | --- |
| `backend/flood_overlay/service.py` | 기본 데이터 경로 `DEFAULT_DATA_DIR` |
| `backend/flood_overlay/examples/fastapi_router.py` | API 참고 라우터의 데이터 경로 |

카탈로그와 지도 파일 안의 경로는 데이터 폴더 기준 상대경로이므로 수정할 필요가 없다. 지도 재변환이나 색인 재생성도 필요 없다. `FloodOverlayStore`에 데이터 경로를 직접 전달하는 다른 코드가 있다면 그 경로도 새 이름으로 변경한다.

```powershell
cd backend
python -m flood_overlay query --bbox 126.97 37.25 127.03 37.31 --limit 1 --output flood_page.geojson
```

처음 전달한 전체 ZIP은 기존 데이터 폴더 이름 기준이다. 새 폴더 이름을 사용할 때는 이 경로 수정본을 함께 적용한다.
