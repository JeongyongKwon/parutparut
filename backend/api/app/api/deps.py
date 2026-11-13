from functools import lru_cache
from pathlib import Path

from app.core.config import settings
from app.repo.base import ParkingRepo
from app.repo.sqlite import SqliteRepo

ROOT = Path(__file__).resolve().parent.parent.parent


def resolve_db_path() -> Path:
    """사용할 DB 경로. BE 연결 모드면 BE 의 DB(BE_DB_PATH 또는 BACKEND_PATH/data/DB_demo.db)와 같은 파일을 쓴다."""
    if settings.backend_path:
        if settings.be_db_path:
            path = Path(settings.be_db_path).expanduser()
            return (path if path.is_absolute() else ROOT / path).resolve()
        base = Path(settings.backend_path).expanduser()
        base = base if base.is_absolute() else (ROOT / base)
        return (base / "data" / "DB_demo.db").resolve()
    p = Path(settings.db_path)
    return p if p.is_absolute() else ROOT / p


@lru_cache
def get_repo() -> ParkingRepo:
    """DB 구현체를 한 번만 만든다. 목록·상세 엔드포인트에서만 쓴다."""
    return SqliteRepo(resolve_db_path())


def get_repo_optional() -> ParkingRepo | None:
    """추천 엔드포인트용. BE 연결 모드에서는 repo 가 필요 없으므로 DB 파일을 열지 않는다."""
    if settings.backend_path:
        return None
    return get_repo()
