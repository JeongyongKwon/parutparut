"""환경변수(.env)에서 설정을 읽는다. 키는 코드에 직접 쓰지 않는다."""
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    # 카카오 REST API 키 (서버에서만 사용, 프론트에 노출 금지)
    kakao_rest_api_key: str = ""

    # 프론트(Next.js) 개발 서버 주소. 배포 후 Vercel 주소를 여기에 추가한다.
    cors_origins: list[str] = ["http://localhost:3000"]

    # 기상청(공공데이터포털) 서비스키. Decoding 키 권장. 서버에서만 사용.
    kma_service_key: str = ""
    use_mock_kma: bool = False
    # 호우특보 조회(기상특보 조회서비스). 키는 KMA_SERVICE_KEY 를 함께 쓴다.
    use_mock_warning: bool = False
    warning_area_name: str = "수원"

    # 외부 API 호출 타임아웃(초)
    http_timeout_sec: float = 3.0

    # 개발 중 쿼터를 아끼기 위한 가짜 응답 스위치
    use_mock_kakao: bool = False
    use_mock_routes: bool = True

    # 개발용 SQLite 파일 (BE 분 DB로 교체 예정). BACKEND_PATH 가 있으면 쓰지 않는다.
    db_path: str = "data/sample.db"

    # BE 분 코드(팀 저장소의 backend 폴더)를 연결하는 설정.
    # 기본으로 이 backend의 추천 코드와 DB_demo를 사용한다.
    backend_path: str = str(Path(__file__).resolve().parents[3])
    # 비우면 BE 의 backend/config.py 기본 DB(DB_demo)를 쓴다. 파일 경로를 넣으면 그 DB를 쓴다.
    be_db_path: str = ""
    # BE 함수가 받는 weather_by_grid 형태. "dict" = {(nx, ny): {...}}, "list" = [{nx, ny, weather}]
    be_weather_format: str = "dict"


settings = Settings()
