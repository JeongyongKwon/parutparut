"""python cli.py --help. 실행 위치와 관계없이 config의 절대 경로를 사용한다."""
import argparse
import json
import config
from database import init_db, import_csv
from demo_example import build_example
from score_candidates import score_candidates
from validation import parse_request


def run_example(path=None, db=None):
    """고정 JSON 후보·기상 입력과 선택 DB로 전체 추천 흐름을 실행한다."""
    payload = build_example() if path is None else json.loads(path.read_text(encoding="utf-8"))
    return score_candidates(**parse_request(payload), db=db)


def main():
    from pathlib import Path
    parser = argparse.ArgumentParser(description="SQLite 주차 추천 도구")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("init-real")
    commands.add_parser("seed-demo")
    load = commands.add_parser("import-csv")
    load.add_argument("path", type=Path)
    demo = commands.add_parser("example")
    demo.add_argument("--input", type=Path)
    args = parser.parse_args()
    if args.command == "init-real":
        init_db(config.DB_real)
        print("DB_real schema ready; 기존 행 유지")
    elif args.command == "seed-demo":
        init_db(config.DB_demo)
        from migrate_v2 import migrate
        migrate(config.DB_demo)
        from migrate_v4 import migrate as migrate_current
        migrate_current(config.DB_demo)
        print(f"DEMO {import_csv(config.ROOT / 'data/demo_parking.csv', config.DB_demo, replace_demo=True)} rows synchronized")
    elif args.command == "import-csv":
        print(f"{import_csv(args.path)} rows upserted into selected DB")
    else:
        print(json.dumps(run_example(args.input), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
