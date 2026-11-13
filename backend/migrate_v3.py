"""구형 진입점: 최신 시설 스키마 이관으로 연결."""
from migrate_v4 import migrate

if __name__ == "__main__":
    print(migrate() or "Already current")
