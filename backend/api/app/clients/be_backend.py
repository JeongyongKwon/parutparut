"""BE 분이 만든 평가·점수 코드(팀 저장소 backend 폴더)를 불러와 호출하는 얇은 어댑터.

- BE 함수는 모두 동기 함수이므로 asyncio.to_thread 로 부른다.
- backend 폴더를 sys.path 에 올려 `from score_candidates import score_candidates` 로 가져온다.
- 함수 인자 이름은 inspect 로 확인해 맞춘다(current / destination / limits / db).
"""
import asyncio
import inspect
import sys
from pathlib import Path

from app.core.config import settings


class BackendUnavailable(Exception):
    """BE 코드를 불러오지 못했다. 메시지에 비밀 정보는 없다."""


_fns: tuple | None = None


def _load():
    global _fns
    if _fns is not None:
        return _fns
    path = Path(settings.backend_path).expanduser().resolve()
    if not (path / "score_candidates.py").exists():
        raise BackendUnavailable(f"BACKEND_PATH 에서 score_candidates.py 를 찾지 못했습니다: {path}")
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))
    try:
        from score_candidates import score_candidates  # type: ignore
        from database import find_parking  # type: ignore
    except Exception as e:  # import 중 오류
        raise BackendUnavailable(f"BE 코드를 불러오지 못했습니다: {type(e).__name__}: {e}") from e
    _fns = (score_candidates, find_parking)
    return _fns


def _db_kwargs(fn) -> dict:
    if settings.be_db_path and "db" in inspect.signature(fn).parameters:
        return {"db": settings.be_db_path}
    return {}


def _find_sync(kakao_ids: list[str]) -> dict:
    _, find_parking = _load()
    return find_parking(kakao_ids, **_db_kwargs(find_parking))


async def find_parking(kakao_ids: list[str]) -> dict[str, dict]:
    """카카오 ID → DB 주차장 dict. DB에 없는 ID 는 빠진다."""
    if not kakao_ids:
        return {}
    return await asyncio.to_thread(_find_sync, list(kakao_ids))


def _score_sync(candidates, weather_rows, current, destination, limits):
    fn, _ = _load()
    params = list(inspect.signature(fn).parameters)
    kw = {}
    for name in params[2:]:
        if name == "current":
            kw[name] = current
        elif name == "destination":
            kw[name] = destination
        elif name.startswith("limit"):
            kw[name] = limits
    kw.update(_db_kwargs(fn))

    forms = ["dict", "list"] if settings.be_weather_format != "list" else ["list", "dict"]
    last: Exception | None = None
    for form in forms:
        if form == "dict":
            wbg = {(r["nx"], r["ny"]): r["weather"] for r in weather_rows}
        else:
            wbg = weather_rows
        try:
            return fn(candidates, wbg, **kw)
        except (TypeError, KeyError, AttributeError) as e:  # 형태가 달라서 나는 오류만 다른 형태로 재시도
            last = e
    raise last  # type: ignore[misc]


async def score(candidates, weather_rows, current, destination, limits) -> dict:
    return await asyncio.to_thread(_score_sync, candidates, weather_rows, current, destination, limits)
