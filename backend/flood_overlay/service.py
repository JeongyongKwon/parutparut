"""Read precompiled weather maps using only the Python standard library."""

from __future__ import annotations

import copy
import gzip
import hashlib
import json
import math
from functools import lru_cache
from pathlib import Path

from .files import json_bytes
from .rules import rule_signature, select_weather

DEFAULT_DATA_DIR = Path(__file__).resolve().parents[1] / "data" / "flood_overlay_data"
_UNSET = object()


class OverlayQueryError(ValueError):
    """Invalid input. An HTTP adapter should return 422."""


class OverlayTooLargeError(OverlayQueryError):
    """A feature or response exceeds the page budget. Return 413."""


def validate_bbox(bbox):
    if bbox is None:
        return None
    if not isinstance(bbox, (tuple, list)) or len(bbox) != 4 or any(isinstance(x, bool) for x in bbox):
        raise OverlayQueryError("bbox must be [west,south,east,north]")
    try:
        w, s, e, n = map(float, bbox)
    except (TypeError, ValueError) as exc:
        raise OverlayQueryError("bbox must contain finite numbers") from exc
    if not all(math.isfinite(x) for x in (w, s, e, n)) or not (-180 <= w < e <= 180 and -90 <= s < n <= 90):
        raise OverlayQueryError("bbox must contain ordered WGS84 bounds")
    return w, s, e, n


def intersects(a, b):
    return a is None or b is not None and a[0] <= b[2] and a[2] >= b[0] and a[1] <= b[3] and a[3] >= b[1]


def _ring_location(ring, x, y):
    inside = False
    for (x1, y1), (x2, y2) in zip(ring, ring[1:]):
        cross = (x - x1) * (y2 - y1) - (y - y1) * (x2 - x1)
        if abs(cross) <= 1e-14 and min(x1, x2) <= x <= max(x1, x2) and min(y1, y2) <= y <= max(y1, y2):
            return 0  # Boundary is included, including a hole's boundary.
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            inside = not inside
    return 1 if inside else -1


def covers_point(feature, lon, lat):
    if not intersects((lon, lat, lon, lat), feature["bbox"]):
        return False
    geometry = feature["geometry"]
    polygons = [geometry["coordinates"]] if geometry["type"] == "Polygon" else geometry["coordinates"]
    for rings in polygons:
        outer = _ring_location(rings[0], lon, lat)
        if outer == 0:
            return True
        if outer == 1:
            holes = [_ring_location(ring, lon, lat) for ring in rings[1:]]
            if 0 in holes or 1 not in holes:
                return True
    return False


class FloodOverlayStore:
    """Immutable data, bounded four-chunk cache, no writes or GIS imports."""

    def __init__(self, data_dir=DEFAULT_DATA_DIR):
        self.data_dir = Path(data_dir).resolve()
        self._catalog = json.loads((self.data_dir / "catalog.json").read_text(encoding="utf-8"))
        if self._catalog.get("schema_version") != "2.0":
            raise RuntimeError("Use the schema 2.0 weather dataset and matching flood_overlay code")
        if self._catalog["policy"]["signature"] != rule_signature():
            raise RuntimeError("Parking rules changed; rebuild weather overlay maps before serving")
        self._grids = {(g["nx"], g["ny"]) for g in self._catalog["grids"]}
        self._chunks = {c["file"]: c for view in self._catalog["views"].values() for c in view["chunks"]}
        self._load = lru_cache(maxsize=4)(self._load_uncached)

    def catalog(self):
        return copy.deepcopy(self._catalog)

    def select(self, weather):
        try:
            return select_weather(weather)
        except ValueError as exc:
            raise OverlayQueryError(str(exc)) from exc

    def _load_uncached(self, relative):
        metadata = self._chunks[relative]
        path = (self.data_dir / relative).resolve()
        if not path.is_relative_to(self.data_dir):
            raise RuntimeError("Unsafe catalog path")
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != metadata["sha256"]:
            raise RuntimeError("Overlay chunk checksum mismatch: " + relative)
        with gzip.open(path, "rb") as stream:
            raw = stream.read(metadata["json_bytes"] + 1)
        if len(raw) != metadata["json_bytes"]:
            raise RuntimeError("Overlay chunk size mismatch: " + relative)
        collection = json.loads(raw)
        if len(collection["features"]) != metadata["feature_count"]:
            raise RuntimeError("Overlay chunk feature count mismatch")
        return collection

    def _plan(self, weather, weather_by_grid, selected_view):
        if sum(x is not _UNSET for x in (weather, weather_by_grid, selected_view)) != 1:
            raise OverlayQueryError("Provide exactly one of weather, weather_by_grid or view_id; no all-scenarios default")
        selections, plan, unknown, extra = [], {}, [], []
        if selected_view is not _UNSET:
            if not isinstance(selected_view, str) or selected_view not in self._catalog["views"]:
                raise OverlayQueryError("Unknown precompiled view_id")
            plan = dict.fromkeys(self._grids, selected_view)
            selections = [{"status": "explicit_view", "view_id": selected_view}]
        elif weather is not _UNSET:
            selection = self.select(weather)
            selections = [selection]
            if selection["view_id"] is None:
                unknown = sorted(self._grids)
            else:
                plan = dict.fromkeys(self._grids, selection["view_id"])
        else:
            if isinstance(weather_by_grid, dict):
                entries = [{"nx": grid[0], "ny": grid[1], "weather": value}
                           for grid, value in weather_by_grid.items()
                           if isinstance(grid, tuple) and len(grid) == 2]
                if len(entries) != len(weather_by_grid):
                    raise OverlayQueryError("weather_by_grid keys must be (nx,ny) tuples")
            elif isinstance(weather_by_grid, list):
                entries = weather_by_grid
            else:
                raise OverlayQueryError("weather_by_grid must be a list or tuple-keyed dictionary")
            seen = set()
            for entry in entries:
                if not isinstance(entry, dict):
                    raise OverlayQueryError("Each weather row must be a dictionary")
                grid = (entry.get("nx"), entry.get("ny"))
                if any(type(x) is not int or x <= 0 for x in grid) or grid in seen:
                    raise OverlayQueryError("Weather grid coordinates must be positive, unique integers")
                seen.add(grid)
                selection = dict(self.select(entry.get("weather")), nx=grid[0], ny=grid[1])
                selections.append(selection)
                if grid not in self._grids:
                    extra.append(grid)
                elif selection["view_id"] is not None:
                    plan[grid] = selection["view_id"]
            unknown = sorted(self._grids - set(plan))
        return selections, plan, unknown, extra

    def query(self, *, weather=_UNSET, weather_by_grid=_UNSET, view_id=_UNSET,
              bbox=None, limit=2000, offset=0, max_bytes=5 * 1024 * 1024):
        bounds = validate_bbox(bbox)
        if type(limit) is not int or not 1 <= limit <= 10000:
            raise OverlayQueryError("limit must be an integer between 1 and 10000")
        if type(offset) is not int or offset < 0:
            raise OverlayQueryError("offset must be a non-negative integer")
        if type(max_bytes) is not int or not 4096 <= max_bytes <= 20 * 1024 * 1024:
            raise OverlayQueryError("max_bytes must be between 4096 and 20971520")
        selections, plan, unknown, extra = self._plan(weather, weather_by_grid, view_id)
        token = hashlib.sha256(json_bytes([self._catalog["dataset_version"], sorted(plan.items()), selections])).hexdigest()[:24]
        result = {"type": "FeatureCollection", "features": [], "numberMatched": 0, "numberReturned": 0,
            "meta": {"schema_version": "2.0", "dataset_version": self._catalog["dataset_version"],
                "selection_token": token, "view_mode": "weather", "label": "기상 조건에 따른 침수 시나리오 영역",
                "status": "weather_unavailable" if not plan and unknown else "partial_weather" if unknown else "ready",
                "weather_scope": "by_grid" if weather_by_grid is not _UNSET else "uniform" if weather is not _UNSET else "explicit_view",
                "selections": selections, "unknown_weather_grids": [list(g) for g in unknown],
                "outside_dataset_grids": [list(g) for g in extra],
                "purpose": "map_display_only", "coordinate_order": "longitude,latitude",
                "bbox_filter": list(bounds) if bounds else None, "spatial_filter": "bbox_intersection",
                "offset": offset, "next_offset": None, "has_more": False, "page_reason": None,
                "non_map_exclusions": "Show separate parking markers for warnings, missing data and other rejection reasons."}}
        used = len(json_bytes(result)) + 512
        total, stopped = 0, False
        for grid, identifier in sorted(plan.items()):
            for chunk in self._catalog["views"][identifier]["chunks"]:
                if (chunk["nx"], chunk["ny"]) != grid or not intersects(bounds, chunk["bbox"]):
                    continue
                for item in self._load(chunk["file"])["features"]:
                    if not intersects(bounds, item["bbox"]):
                        continue
                    position = total
                    total += 1
                    if position < offset or stopped:
                        continue
                    size = len(json_bytes(item)) + 1
                    if len(result["features"]) >= limit or used + size > max_bytes:
                        if not result["features"] and used + size > max_bytes:
                            raise OverlayTooLargeError("One feature exceeds the response budget; increase max_bytes or zoom in")
                        stopped = True
                        result["meta"]["page_reason"] = "limit" if len(result["features"]) >= limit else "max_bytes"
                        continue
                    result["features"].append(copy.deepcopy(item))
                    used += size
        count = len(result["features"])
        more = offset + count < total
        result.update(numberMatched=total, numberReturned=count)
        result["meta"].update(has_more=more, next_offset=offset + count if more else None)
        if count:
            boxes = [f["bbox"] for f in result["features"]]
            result["bbox"] = [min(b[0] for b in boxes), min(b[1] for b in boxes),
                              max(b[2] for b in boxes), max(b[3] for b in boxes)]
        if len(json_bytes(result)) > max_bytes:
            raise OverlayTooLargeError("Response metadata exceeds max_bytes")
        return result

    def parking_alignment(self, parking, weather):
        """Expose inconsistencies; do not alter polygons to force DB agreement."""
        from evaluate_risk import evaluate_risk

        selection = self.select(weather)
        risk = evaluate_risk(parking, weather)
        included = None
        if selection["view_id"] is not None:
            grid = (parking["kma_nx"], parking["kma_ny"])
            view = self._catalog["views"][selection["view_id"]]
            if grid in self._grids:
                included = any(covers_point(item, parking["longitude"], parking["latitude"])
                    for chunk in view["chunks"] if (chunk["nx"], chunk["ny"]) == grid
                    for item in self._load(chunk["file"])["features"])
        map_excluded = any(x.endswith("_flood_map") for x in risk["reason_codes"])
        checked = risk["map_evaluations"]
        expected = True if any(x["included"] == 1 for x in checked) else (
            None if not risk["timeline"] or any(x["included"] is None for x in checked) else False)
        return {"parking_id": parking["parking_id"], "risk": risk, "view_id": selection["view_id"],
                "display_included": included, "db_map_included": expected,
                "alignment": "not_comparable" if included is None or expected is None else "matched" if included == expected else "source_db_mismatch",
                "requires_separate_marker": risk["excluded"] and (not map_excluded or not included)}
