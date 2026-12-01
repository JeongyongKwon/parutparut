"""Read-only overlay queries; no FastAPI, GIS package, network or DB mutations."""

from __future__ import annotations

import json
import math
import sqlite3
import zlib
from contextlib import closing
from pathlib import Path
from typing import Iterable, Sequence

DEFAULT_DATA_DIR = Path(__file__).resolve().parents[1] / "data" / "flood_overlay_data"
KINDS = {"urban", "local_river", "national_river"}


class OverlayQueryError(ValueError):
    """Invalid filters; an API adapter should map this to HTTP 422."""


class OverlayTooLargeError(OverlayQueryError):
    """One polygon exceeds the page budget. Map to HTTP 413 and ask to zoom/filter."""


def _integers(values: Iterable[int] | None, label: str) -> list[int] | None:
    if values is None:
        return None
    result = list(values)
    if not result or any(type(x) is not int or x <= 0 for x in result):
        raise OverlayQueryError(f"{label} must contain positive integers")
    return sorted(set(result))


def validate_bbox(bbox: Sequence[float] | None) -> tuple[float, ...] | None:
    if bbox is None:
        return None
    if len(bbox) != 4 or any(isinstance(x, bool) for x in bbox):
        raise OverlayQueryError("bbox must be [west, south, east, north]")
    try:
        w, s, e, n = (float(x) for x in bbox)
    except (TypeError, ValueError) as exc:
        raise OverlayQueryError("bbox must contain four finite numbers") from exc
    if not all(math.isfinite(x) for x in (w, s, e, n)):
        raise OverlayQueryError("bbox must contain four finite numbers")
    if not (-180 <= w < e <= 180 and -90 <= s < n <= 90):
        raise OverlayQueryError("bbox must be ordered WGS84 bounds; no antimeridian crossing")
    return w, s, e, n


class FloodOverlayStore:
    """Create once per process; each query opens a short-lived read-only connection.

    The generated data directory is immutable while a process is serving it.
    Replace the directory and restart the process for a new dataset.
    """

    def __init__(self, data_dir: str | Path = DEFAULT_DATA_DIR):
        self.data_dir = Path(data_dir).resolve()
        self.index_path = self.data_dir / "overlay.sqlite"
        self._catalog = json.loads((self.data_dir / "catalog.json").read_text(encoding="utf-8"))
        if self._catalog.get("schema_version") != "1.1":
            raise RuntimeError("Unsupported flood overlay schema")
        if not self.index_path.is_file():
            raise FileNotFoundError(self.index_path)
        with self._connect() as conn:
            version = conn.execute("SELECT value FROM metadata WHERE key='dataset_version'").fetchone()
            encoding = conn.execute("SELECT value FROM metadata WHERE key='feature_encoding'").fetchone()
        if version is None or version[0] != self._catalog["dataset_version"]:
            raise RuntimeError("catalog.json and overlay.sqlite must come from the same build")
        if encoding is None or encoding[0] != "zlib_utf8":
            raise RuntimeError("Unsupported flood overlay index encoding; rebuild the index")

    def _connect(self):
        return closing(sqlite3.connect(self.index_path.as_uri() + "?mode=ro", uri=True))

    def catalog(self) -> dict:
        """Available layers, source coverage, file sizes and version (no geometry)."""
        # Return a defensive copy: a caller must not mutate a shared catalog.
        return json.loads(json.dumps(self._catalog, ensure_ascii=False))

    def query(
        self, *, bbox: Sequence[float] | None = None, mode: str = 'auto',
        flood_types: Iterable[str] | None = None,
        return_periods: Iterable[int] | None = None,
        district_codes: Iterable[str] | None = None,
        limit: int = 2000, offset: int = 0,
        max_bytes: int = 5 * 1024 * 1024,
    ) -> dict:
        """GeoJSON page, filtered by bounding-box overlap (not polygon clipping).

        Continue with meta.next_offset until null. Filters and dataset_version must
        stay fixed across pages. Default auto selects the dissolved merged area
        unless explicit layer filters are provided. mode='layers' without filters
        returns all separate layers. [] is invalid.
        Absent source combinations are not evidence of no flood risk.
        """
        bounds = validate_bbox(bbox)
        if mode not in {'auto', 'merged', 'layers'}:
            raise OverlayQueryError('mode must be auto, merged or layers')
        has_filters = any(x is not None for x in (flood_types, return_periods, district_codes))
        if mode == 'auto':
            mode = 'layers' if has_filters else 'merged'
        if mode == 'merged' and has_filters:
            raise OverlayQueryError('merged mode includes all scenarios; use layers mode for filters')
        if type(limit) is not int or not 1 <= limit <= 10000:
            raise OverlayQueryError("limit must be an integer between 1 and 10000")
        if type(offset) is not int or offset < 0:
            raise OverlayQueryError("offset must be a non-negative integer")
        if type(max_bytes) is not int or not 4096 <= max_bytes <= 20 * 1024 * 1024:
            raise OverlayQueryError("max_bytes must be between 4096 and 20971520")
        types = None if flood_types is None else sorted(set(flood_types))
        if types is not None and (not types or not set(types) <= KINDS):
            raise OverlayQueryError("flood_types: urban, local_river, national_river")
        periods = _integers(return_periods, "return_periods")
        if periods is not None and not set(periods) <= {30, 50, 80, 100, 200, 500}:
            raise OverlayQueryError("return_periods: 30, 50, 80, 100, 200, 500")
        districts = None if district_codes is None else sorted(set(district_codes))
        if districts is not None and (not districts or not set(districts) <= {"41111", "41113", "41115", "41117"}):
            raise OverlayQueryError("district_codes: 41111, 41113, 41115, 41117")
        clauses, args = [], []
        for column, values in (("f.flood_type", types), ("f.return_period", periods), ("f.district_code", districts)):
            if values is not None:
                clauses.append(column + " IN (" + ",".join("?" for _ in values) + ")")
                args.extend(values)
        from_sql = 'merged_features f' if mode == 'merged' else 'features f'
        if bounds:
            w, s, e, n = bounds
            bounds_table = 'merged_bounds' if mode == 'merged' else 'feature_bounds'
            from_sql += f' JOIN {bounds_table} b ON f.fid=b.fid'
            # RTree uses float32 outward rounding. Recheck original double bounds.
            clauses += ["b.minx<=?", "b.maxx>=?", "b.miny<=?", "b.maxy>=?",
                        "f.minx<=?", "f.maxx>=?", "f.miny<=?", "f.maxy>=?"]
            args += [e, w, n, s, e, w, n, s]
        where = " WHERE " + " AND ".join(clauses) if clauses else ""
        selected = [x["layer_id"] for x in self._catalog["layers"]
                    if (types is None or x["flood_type"] in types)
                    and (periods is None or x["return_period_years"] in periods)
                    and (districts is None or x["district_code"] in districts)]
        if mode == 'merged':
            selected = [self._catalog['merged']['layer_id']]
        result = {
            "type": "FeatureCollection", "features": [], "numberMatched": 0, "numberReturned": 0,
            "meta": {"schema_version": "1.1", "dataset_version": self._catalog["dataset_version"],
                     "view_mode": mode,
                     "label": '침수예상 영역(전체 시나리오 통합)' if mode == 'merged' else '침수예상 영역(선택 시나리오)',
                     "source_layer_count": self._catalog['merged']['source_layer_count'] if mode == 'merged' else len(selected),
                     "purpose": "map_display_only", "coordinate_order": "longitude,latitude",
                     "bbox_filter": list(bounds) if bounds else None, "spatial_filter": "bbox_intersection",
                     "selected_layer_ids": selected, "offset": offset, "next_offset": None,
                     "has_more": False, "page_reason": None},
        }
        # Reserve space for the envelope; enforce the final serialized byte budget too.
        used = len(json.dumps(result, ensure_ascii=False, separators=(",", ":")).encode("utf-8")) + 512
        with self._connect() as conn:
            total = conn.execute("SELECT count(*) FROM " + from_sql + where, args).fetchone()[0]
            rows = conn.execute("SELECT f.geojson,f.json_bytes FROM " + from_sql + where + " ORDER BY f.fid LIMIT ? OFFSET ?",
                                [*args, limit, offset])
            for encoded, json_bytes in rows:
                size = json_bytes + 1
                if used + size > max_bytes:
                    if not result["features"]:
                        raise OverlayTooLargeError("A single polygon exceeds max_bytes; increase the server page budget")
                    result["meta"]["page_reason"] = "max_bytes"
                    break
                result["features"].append(json.loads(zlib.decompress(encoded)))
                used += size
        count = len(result["features"])
        more = offset + count < total
        result.update(numberMatched=total, numberReturned=count)
        result["meta"].update(has_more=more, next_offset=offset + count if more else None)
        if more and result["meta"]["page_reason"] is None:
            result["meta"]["page_reason"] = "limit"
        # Bbox is the extent of returned geometry, never the requested viewport.
        if count:
            boxes = [f["bbox"] for f in result["features"]]
            result["bbox"] = [min(b[0] for b in boxes), min(b[1] for b in boxes),
                              max(b[2] for b in boxes), max(b[3] for b in boxes)]
        if len(json.dumps(result, ensure_ascii=False, separators=(",", ":")).encode("utf-8")) > max_bytes:
            raise OverlayTooLargeError("Response envelope exceeds max_bytes")
        return result
