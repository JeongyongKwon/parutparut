"""python cli.py --help. 실행 위치와 관계없이 config의 절대 경로를 사용한다."""
import argparse
import json
from pathlib import Path

import config
from database import init_db, import_csv
from score_candidates import score_candidates
from validation import parse_request


def run_example(path):
    """JSON 후보·기상 입력으로 실제 DB의 추천 계산을 실행한다."""
    payload = json.loads(path.read_text(encoding="utf-8"))
    return score_candidates(**parse_request(payload), db=config.DB_real)


def main():
    parser = argparse.ArgumentParser(description="SQLite 주차 추천 도구")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("init-real")
    load = commands.add_parser("import-csv")
    load.add_argument("path", type=Path)
    example = commands.add_parser("example")
    example.add_argument("--input", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "init-real":
        init_db(config.DB_real)
        print("DB_real schema ready; 기존 행 유지")
    elif args.command == "import-csv":
        print(f"{import_csv(args.path, config.DB_real)} rows upserted into DB_real")
    else:
        print(json.dumps(run_example(args.input), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
