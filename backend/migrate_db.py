"""기존 단일 kakao_id를 JSON 배열로 이관한다. 기존 DB를 백업한 뒤 트랜잭션으로 처리."""
import sqlite3
import json
from datetime import datetime
from contextlib import closing
import config


def migrate(db):
    """행/내부 ID를 유지하여 스키마 v2로 이관한다. 이미 v2이면 변경하지 않는다."""
    with closing(sqlite3.connect(db)) as connection:
        connection.row_factory = sqlite3.Row
        fields = [r[1] for r in connection.execute('PRAGMA table_info(parking)')]
        if 'kakao_ids' in fields:
            return
        if 'kakao_id' not in fields:
            raise ValueError('예상하지 않은 스키마: 자동 변경 중단')
        backup = config.ROOT / 'backups' / (db.name + '.' + datetime.now().strftime('%Y%m%d%H%M%S%f') + '.db')
        backup.parent.mkdir(exist_ok=True)
        with closing(sqlite3.connect(backup)) as target:
            connection.backup(target)
        with connection:
            connection.execute('BEGIN IMMEDIATE')
            rows = [dict(r) for r in connection.execute('SELECT * FROM parking')]
            connection.execute('ALTER TABLE parking RENAME TO parking_v1')
            connection.execute((config.ROOT / 'schema.sql').read_text(encoding='utf-8'))
            for row in rows:
                row['kakao_ids'] = json.dumps([row.pop('kakao_id')] if row['kakao_id'] is not None else [])
                row.pop('kakao_id', None)
                from database import FIELDS
                row = {key: value for key, value in row.items() if key in FIELDS}
                connection.execute(f"INSERT INTO parking ({','.join(row)}) VALUES ({','.join('?' for _ in row)})", list(row.values()))
            connection.execute('DROP TABLE parking_v1')


if __name__ == '__main__':
    for path in (config.DB_demo,):
        if path.exists():
            migrate(path)
