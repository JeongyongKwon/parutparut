"""시설 분류 단일화. 추천 로직은 v2 유지, DB 스키마만 이관한다."""
import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path
import config
from database import FIELDS
from risk_rules import FACILITY_TYPES

LEGACY_FIELDS = {'roof_type', *(f'flood_depth_{y}y_m' for y in (30,50,80,100,500))}


def migrate(db=None, *, backup_dir=None):
    """백업 후 트랜잭션으로 이관. 시설 외 값/행/인덱스 보존, 반복 실행 가능."""
    path = Path(db or config.DB_demo).resolve()
    with closing(sqlite3.connect(path.as_uri() + '?mode=rw', uri=True)) as c:
        c.row_factory = sqlite3.Row
        columns = {r[1] for r in c.execute('PRAGMA table_info(parking)')}
        ddl = c.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='parking'").fetchone()[0]
        if columns - set(FIELDS) - LEGACY_FIELDS or set(FIELDS) - columns:
            raise ValueError('예상하지 않은 컬럼: 이관 중단, DB 보존')
        rows = [dict(r) for r in c.execute('SELECT * FROM parking ORDER BY parking_id')]
        if (columns == set(FIELDS) and "'parking_tower'" in ddl
                and not any("'" + t + "'" in ddl for t in ('mixed','building_attached'))
                and all(r['facility_type'] in FACILITY_TYPES for r in rows)):
            return None
        converted = []
        for row in rows:
            item = {f: row[f] for f in FIELDS}
            if row.get('roof_type') in ('underground', 'mixed') or item['facility_type'] == 'underground':
                item['facility_type'] = 'underground'
            elif item['facility_type'] not in FACILITY_TYPES:
                item['facility_type'] = 'unknown'
            converted.append(item)
        folder = Path(backup_dir) if backup_dir is not None else config.ROOT / 'backups'
        folder.mkdir(parents=True, exist_ok=True)
        backup = folder / (path.stem + '_before_facility_' + datetime.now().strftime('%Y%m%d_%H%M%S_%f') + '.db')
        with closing(sqlite3.connect(backup)) as saved:
            c.backup(saved)
        objects = c.execute("SELECT sql FROM sqlite_master WHERE tbl_name='parking' AND type IN ('index','trigger') AND sql IS NOT NULL").fetchall()
        schema = (config.ROOT / 'schema.sql').read_text(encoding='utf-8')
        names = ','.join(FIELDS)
        with c:
            c.execute('BEGIN IMMEDIATE')
            c.execute(schema.replace('IF NOT EXISTS parking (', 'parking_v4 (', 1))
            c.executemany(f"INSERT INTO parking_v4 ({names}) VALUES ({','.join('?' for _ in FIELDS)})",
                          [[row[f] for f in FIELDS] for row in converted])
            c.execute('DROP TABLE parking')
            c.execute('ALTER TABLE parking_v4 RENAME TO parking')
            for (sql,) in objects:
                c.execute(sql)
            after = [dict(r) for r in c.execute('SELECT * FROM parking ORDER BY parking_id')]
            if after != converted or c.execute('PRAGMA integrity_check').fetchone()[0] != 'ok':
                raise ValueError('이관 검증 실패: rollback')
        return backup


if __name__ == '__main__':
    print(migrate() or '이미 최신 스키마입니다.')
