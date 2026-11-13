"""기존 단일 테이블을 보존하며 v2 컬럼 추가. 기본 대상은 데모 DB만."""
import sqlite3
from pathlib import Path
from datetime import datetime
from contextlib import closing
import config
from risk_rules import NEW_COLUMNS


def migrate(db=None, *, backup_dir=None):
    """선택 DB 백업 후 부족한 컬럼만 추가한다. 기존 값과 ID를 보존한다."""
    path=Path(db or config.DB_demo).resolve()
    with closing(sqlite3.connect(path.as_uri()+'?mode=rw',uri=True)) as c:
        existing={r[1] for r in c.execute('pragma table_info(parking)')}
        missing=set(NEW_COLUMNS)-existing
        if not missing:return
        folder=Path(backup_dir) if backup_dir is not None else config.ROOT/'backups'
        folder.mkdir(parents=True, exist_ok=True)
        backup=folder/(path.stem+'_v2_'+datetime.now().strftime('%Y%m%d_%H%M%S_%f')+'.db')
        with closing(sqlite3.connect(backup)) as saved:c.backup(saved)
        with c:
            for name,definition in NEW_COLUMNS.items():
                if name in missing:c.execute(f'ALTER TABLE parking ADD COLUMN {name} {definition}')

if __name__=='__main__':migrate()
