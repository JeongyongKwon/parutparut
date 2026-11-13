"""데모 수심 컬럼 제거 및 시설 유형 제약 이관. 기본 대상은 DB_demo."""
import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path
import config
from database import FIELDS

LEGACY_DEPTH_FIELDS = {f'flood_depth_{year}y_m' for year in (30, 50, 80, 100, 500)}


def migrate(db=None):
    """선택 DB를 백업하고 행/ID/현재 필드를 보존한다. 재실행은 변경 없이 종료."""
    path = Path(db or config.DB_demo).resolve()
    with closing(sqlite3.connect(path.as_uri() + '?mode=rw', uri=True)) as connection:
        columns = {r[1] for r in connection.execute('PRAGMA table_info(parking)')}
        sql = connection.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='parking'").fetchone()[0]
        if not columns.intersection(LEGACY_DEPTH_FIELDS) and "'underground'" in sql.split('facility_type', 1)[1]:
            return None
        if columns - set(FIELDS) - LEGACY_DEPTH_FIELDS or set(FIELDS) - columns:
            raise ValueError('예상하지 않은 컬럼: 이관 중단, 기존 DB 보존')
        folder = config.ROOT / 'backups'
        folder.mkdir(exist_ok=True)
        backup = folder / (path.stem + '_v3_' + datetime.now().strftime('%Y%m%d_%H%M%S_%f') + '.db')
        with closing(sqlite3.connect(backup)) as saved:
            connection.backup(saved)
        objects = connection.execute("SELECT sql FROM sqlite_master WHERE tbl_name='parking' AND type IN ('index','trigger') AND sql IS NOT NULL").fetchall()
        names = ','.join(FIELDS)
        before = connection.execute(f'SELECT {names} FROM parking ORDER BY parking_id').fetchall()
        schema = (config.ROOT / 'schema.sql').read_text(encoding='utf-8')
        with connection:
            connection.execute('BEGIN IMMEDIATE')
            connection.execute(schema.replace('IF NOT EXISTS parking (', 'parking_v3 (', 1))
            connection.execute(f'INSERT INTO parking_v3 ({names}) SELECT {names} FROM parking')
            connection.execute('DROP TABLE parking')
            connection.execute('ALTER TABLE parking_v3 RENAME TO parking')
            for (ddl,) in objects:
                connection.execute(ddl)
            after = connection.execute(f'SELECT {names} FROM parking ORDER BY parking_id').fetchall()
            if before != after or connection.execute('PRAGMA integrity_check').fetchone()[0] != 'ok':
                raise ValueError('이관 검증 실패: rollback')
        return backup


if __name__ == '__main__':
    print(migrate() or '이미 최신 스키마입니다.')
