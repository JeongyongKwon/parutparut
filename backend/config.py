"""DB 선택은 이 파일 한 곳에서 수정한다. 연결 객체가 아닌 파일 경로다."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DB_demo = ROOT / "data" / "DB_demo.db"
DB_real = ROOT / "data" / "DB_real.db"
DB = DB_demo
