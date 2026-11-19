"""Vercel 배포용 진입점. Root Directory를 backend 로 두고 배포할 때 Vercel이 이 파일의 app 을 찾는다.

실제 앱은 backend/api/app/main.py 에 있다. app 패키지를 찾을 수 있도록 backend/api 를 import 경로에 넣어 준다.
로컬 개발은 지금처럼 backend/api 에서 `uvicorn app.main:app --reload` 로 실행하면 되고, 이 파일은 쓰지 않는다.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "api"))

from app.main import app  # noqa: E402,F401
