"""Run from backend: python -m flood_overlay catalog|query|build."""

import argparse
import json
from pathlib import Path

from .service import DEFAULT_DATA_DIR, FloodOverlayStore, OverlayQueryError


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("catalog")
    query = sub.add_parser("query")
    query.add_argument('--mode', choices=['auto', 'merged', 'layers'], default='auto')
    query.add_argument("--bbox", nargs=4, type=float, metavar=("W", "S", "E", "N"))
    query.add_argument("--flood-type", action="append", choices=["urban", "local_river", "national_river"])
    query.add_argument("--return-period", action="append", type=int)
    query.add_argument("--district", action="append")
    query.add_argument("--limit", type=int, default=2000)
    query.add_argument("--offset", type=int, default=0)
    query.add_argument("--output", type=Path, required=True)
    build = sub.add_parser("build")
    build.add_argument("--source", type=Path, default=Path(__file__).resolve().parents[1] / "지도")
    build.add_argument("--tolerance-m", type=float, default=2.0)
    args = parser.parse_args()
    if args.command == "build":
        from .build import build_dataset
        build_dataset(args.source, args.data_dir, args.tolerance_m)
        return
    store = FloodOverlayStore(args.data_dir)
    if args.command == "catalog":
        print(json.dumps(store.catalog(), ensure_ascii=True, indent=2))
    else:
        try:
            result = store.query(bbox=args.bbox, mode=args.mode, flood_types=args.flood_type,
                                 return_periods=args.return_period, district_codes=args.district,
                                 limit=args.limit, offset=args.offset)
        except OverlayQueryError as exc:
            parser.error(str(exc))
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        print(json.dumps({"output": str(args.output), "numberReturned": result["numberReturned"],
                          "numberMatched": result["numberMatched"], "next_offset": result["meta"]["next_offset"]}))


if __name__ == "__main__":
    main()
