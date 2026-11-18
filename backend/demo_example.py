"""현재 데모 CSV로 오프라인 추천 예제를 구성한다."""
import csv
import json

import config


def build_example(rain=0, *, warning="none"):
    with (config.ROOT / "data/demo_parking.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))

    candidates = []
    grids = set()
    for row in rows:
        ids = json.loads(row["kakao_ids"])
        if ids:
            candidates.append(dict(kakao_id=ids[0], driving_time_min=10, walking_distance_m=100))
        if all(row[key] not in ("", "NULL") for key in ("kma_nx", "kma_ny")):
            grids.add((int(row["kma_nx"]), int(row["kma_ny"])))

    return {
        "current": {"lon": 127.03, "lat": 37.26},
        "destination": {"lon": 127.015, "lat": 37.277},
        "limits": {"fee_per_hour": 3400},
        "candidates": candidates,
        "weather_by_grid": [
            {"nx": nx, "ny": ny, "weather": {
                "current_mm_h": rain, "forecast_mm_h": [0, 0, 0],
                "warning_level": warning, "degraded": False, "source": "DEMO synthetic",
            }}
            for nx, ny in sorted(grids)
        ],
    }
