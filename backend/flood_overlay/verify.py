"""Offline validation of generated files and read-only diagnostic against parking DB.

Run from backend: python -m flood_overlay.verify
Requires requirements-build.txt. Does not update source maps or parking data.
"""

import argparse
import gzip
import json
import math
import sqlite3
from contextlib import closing
from pathlib import Path

import shapely
from shapely.geometry import Point, shape

from .build import DISTRICTS, digest, polygon_parts, write_json
from .service import DEFAULT_DATA_DIR, FloodOverlayStore


def verify(data_dir: Path, parking_db: Path | None = None):
    store = FloodOverlayStore(data_dir)
    catalog = store.catalog()
    errors, layers, mismatches = [], [], []
    parking_rows = []
    compared = 0
    if parking_db:
        with closing(sqlite3.connect(parking_db.resolve().as_uri() + "?mode=ro", uri=True)) as conn:
            conn.row_factory = sqlite3.Row
            parking_rows = [dict(row) for row in conn.execute("SELECT * FROM parking ORDER BY parking_id")]
    for layer in [*catalog['layers'], catalog['merged']]:
        is_merged = layer['flood_type'] == 'merged'
        info = {"layer_id": layer["layer_id"]}
        full_geometries = []
        for variant in ("full", "display"):
            meta = layer[variant]
            path = data_dir / meta["file"]
            if digest(path) != meta["sha256"]:
                errors.append(f"{meta['file']}: SHA256 mismatch")
            gz = path.with_suffix(path.suffix + ".gz")
            if digest(gz) != meta["gzip_sha256"]:
                errors.append(f"{gz.name}: SHA256 mismatch")
            with gzip.open(gz, "rb") as f:
                import hashlib
                if hashlib.file_digest(f, "sha256").hexdigest() != meta["sha256"]:
                    errors.append(f"{gz.name}: decompressed content mismatch")
            fc = json.loads(path.read_text(encoding="utf-8"))
            ids = set()
            vertices, holes = 0, 0
            merged_geometries = []
            for item in fc["features"]:
                geom = shape(item["geometry"])
                if item["id"] in ids:
                    errors.append(f"duplicate ID: {item['id']}")
                ids.add(item["id"])
                if geom.is_empty or not geom.is_valid:
                    errors.append(f"invalid or empty geometry: {item['id']}")
                if item["properties"]["layer_id"] != layer["layer_id"]:
                    errors.append(f"wrong layer: {item['id']}")
                if list(geom.bounds) != item["bbox"]:
                    errors.append(f"wrong feature bbox: {item['id']}")
                if not all(math.isfinite(x) for x in item["bbox"]):
                    errors.append(f"non-finite coordinate: {item['id']}")
                for polygon in polygon_parts(geom):
                    rings = [polygon.exterior, *polygon.interiors]
                    if not polygon.exterior.is_ccw or any(r.is_ccw for r in polygon.interiors):
                        errors.append(f"wrong ring orientation: {item['id']}")
                    if any(len(r.coords) < 4 or r.coords[0] != r.coords[-1] for r in rings):
                        errors.append(f"invalid ring: {item['id']}")
                    holes += len(polygon.interiors)
                vertices += int(shapely.get_num_coordinates(geom))
                if is_merged:
                    merged_geometries.append(geom)
                if variant == "full":
                    shapely.prepare(geom)
                    full_geometries.append(geom)
            if len(fc["features"]) != meta["feature_count"] or vertices != meta["vertices"] or holes != meta["holes"]:
                errors.append(f"{meta['file']}: statistics mismatch")
            info[variant] = {"feature_count": len(fc["features"]), "vertices": vertices, "holes": holes}
            if is_merged and merged_geometries:
                combined = shapely.union_all(merged_geometries)
                overlap = sum(g.area for g in merged_geometries) - combined.area
                if overlap > max(1e-16, combined.area * 1e-9):
                    errors.append(f'merged {variant}: polygons overlap')
                info[variant]['overlap_area_degrees2'] = max(0.0, overlap)
            del fc
        with store._connect() as conn:
            table = 'merged_features' if is_merged else 'features'
            index_count = conn.execute(f"SELECT count(*) FROM {table} WHERE layer_id=?", (layer["layer_id"],)).fetchone()[0]
        if index_count != layer["display"]["feature_count"]:
            errors.append(f"{layer['layer_id']}: index count mismatch")
        # This diagnostic does not change risk rules; inspect discrepancies separately.
        field = None if is_merged else f"{layer['flood_type']}_flood_{layer['return_period_years']}y"
        for row in ([] if is_merged else parking_rows):
            if DISTRICTS[layer["district_code"]] not in row["address"]:
                continue
            point = Point(row["longitude"], row["latitude"])
            included = int(any(g.covers(point) for g in full_geometries))
            compared += 1
            if row[field] != included:
                distance_m_approx = min(g.boundary.distance(point) for g in full_geometries) * 111000
                mismatches.append({"parking_id": row["parking_id"], "layer_id": layer["layer_id"],
                                   "db_value": row[field], "geojson_included": included,
                                   "boundary_distance_m_approx": distance_m_approx})
        layers.append(info)
        print(f"verified {layer['layer_id']}", flush=True)
    with store._connect() as conn:
        integrity = conn.execute("PRAGMA integrity_check").fetchone()[0]
        count = conn.execute("SELECT count(*) FROM features").fetchone()[0]
        bounds_count = conn.execute("SELECT count(*) FROM feature_bounds").fetchone()[0]
        merged_count = conn.execute('SELECT count(*) FROM merged_features').fetchone()[0]
        merged_bounds_count = conn.execute('SELECT count(*) FROM merged_bounds').fetchone()[0]
    if integrity != "ok" or count != bounds_count or count != catalog["index"]["feature_count"]:
        errors.append("spatial index integrity or count mismatch")
    if digest(data_dir / "overlay.sqlite") != catalog["index"]["sha256"]:
        errors.append("spatial index hash mismatch")
    if merged_count != merged_bounds_count or merged_count != catalog['merged']['display']['feature_count']:
        errors.append('merged spatial index count mismatch')
    if sorted(catalog['merged']['source_layer_ids']) != sorted(x['layer_id'] for x in catalog['layers']):
        errors.append('merged view does not include every provided layer')
    report = {"status": "passed" if not errors else "failed", "dataset_version": catalog["dataset_version"],
              "layer_count": len(catalog['layers']), "merged_view_count": 1,
              "default_view": catalog['default_view'], "file_count_checked": len(layers) * 4,
              "merged_index_feature_count": merged_count,
              "index_integrity": integrity, "index_feature_count": count, "layers": layers,
              "parking_diagnostic": {"parking_count": len(parking_rows), "comparisons": compared,
                  "mismatch_count": len(mismatches), "mismatches": mismatches,
                  "note": "Only provided district/scenario combinations are compared. No DB values are changed."},
              "errors": errors}
    write_json(data_dir / "VERIFICATION.json", report)
    print(json.dumps({k: v for k, v in report.items() if k not in {"layers"}}, ensure_ascii=True), flush=True)
    if errors:
        raise RuntimeError("Overlay verification failed; see VERIFICATION.json")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR)
    parser.add_argument("--parking-db", type=Path)
    args = parser.parse_args()
    verify(args.data_dir.resolve(), args.parking_db)
