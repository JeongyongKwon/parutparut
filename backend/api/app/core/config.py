"""환경변수(.env)에서 설정을 읽는다. 키는 코드에 직접 쓰지 않는다."""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    # 카카오 REST API 키 (서버에서만 사용, 프론트에 노출 금지)
    kakao_rest_api_key: str = ""
    # 카카오맵 JavaScript 키 (ChatGPT 위젯 지도용. 브라우저에 노출되므로 카카오 콘솔에서 도메인을 제한한다)
    kakao_js_key: str = ""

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

    # 생략하면 이 프로젝트의 backend와 data/DB_demo.db를 사용한다.
    backend_path: str = ""
    be_db_path: str = ""


settings = Settings()
