from functools import lru_cache
from pathlib import Path

from app.core.config import settings
from app.repo.base import ParkingRepo
from app.repo.sqlite import SqliteRepo

ROOT = Path(__file__).resolve().parent.parent.parent


@lru_cache
def get_repo() -> ParkingRepo:
    """DB 구현체를 한 번만 만든다. 상대 경로는 프로젝트 루트 기준."""
    p = Path(settings.db_path)
    return SqliteRepo(p if p.is_absolute() else ROOT / p)
