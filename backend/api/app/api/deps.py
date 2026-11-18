from functools import lru_cache
from pathlib import Path

from app.core.config import settings
from app.repo.base import ParkingRepo
from app.repo.sqlite import SqliteRepo

ROOT = Path(__file__).resolve().parent.parent.parent


def resolve_backend_path() -> Path:
    configured = settings.backend_path.strip()
    if not configured:
        return ROOT.parent
    path = Path(configured).expanduser()
    return (path if path.is_absolute() else ROOT / path).resolve()


def resolve_db_path() -> Path:
    """목록·상세와 추천이 함께 읽는 DB 경로."""
    if settings.be_db_path:
        path = Path(settings.be_db_path).expanduser()
        return (path if path.is_absolute() else ROOT / path).resolve()
    return resolve_backend_path() / "data" / "DB_demo.db"


@lru_cache
def get_repo() -> ParkingRepo:
    """DB 구현체를 한 번만 만든다. 목록·상세 엔드포인트에서만 쓴다."""
    return SqliteRepo(resolve_db_path())
