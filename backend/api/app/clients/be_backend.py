"""BE 분이 만든 평가·점수 코드(팀 저장소 backend 폴더)를 불러와 호출하는 얇은 어댑터.

- BE 함수는 모두 동기 함수이므로 asyncio.to_thread 로 부른다.
- backend 폴더를 sys.path 에 올려 `from score_candidates import score_candidates` 로 가져온다.
"""
import asyncio
import sys

from app.api.deps import resolve_backend_path, resolve_db_path


class BackendUnavailable(Exception):
    """BE 코드를 불러오지 못했다. 메시지에 비밀 정보는 없다."""


_fns: tuple | None = None


def _load():
    global _fns
    if _fns is not None:
        return _fns
    path = resolve_backend_path()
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


def _find_sync(kakao_ids: list[str]) -> dict:
    _, find_parking = _load()
    return find_parking(kakao_ids, db=resolve_db_path())


async def find_parking(kakao_ids: list[str]) -> dict[str, dict]:
    """카카오 ID → DB 주차장 dict. DB에 없는 ID 는 빠진다."""
    if not kakao_ids:
        return {}
    return await asyncio.to_thread(_find_sync, list(kakao_ids))


def _score_sync(candidates, weather_rows, current, destination, limits):
    fn, _ = _load()
    wbg = {(r["nx"], r["ny"]): r["weather"] for r in weather_rows}
    return fn(candidates, wbg, current=current, destination=destination,
              limits=limits, db=resolve_db_path())


async def score(candidates, weather_rows, current, destination, limits) -> dict:
    return await asyncio.to_thread(_score_sync, candidates, weather_rows, current, destination, limits)
