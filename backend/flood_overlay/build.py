"""Offline SHP ZIP -> WGS84 GeoJSON and a read-only display spatial index."""

from __future__ import annotations

import gzip
import hashlib
import io
import json
import math
import re
import sqlite3
import zlib
from contextlib import closing
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pyproj
import shapefile
import shapely
from pyproj import CRS, Transformer
from shapely.geometry import LinearRing, MultiPolygon, Polygon, mapping, shape
from shapely.ops import transform

DISTRICTS = {"41111": "장안구", "41113": "권선구", "41115": "팔달구", "41117": "영통구"}
LABELS = {"urban": "도시침수", "local_river": "지방하천", "national_river": "국가하천"}
SOURCE_PATTERN = re.compile(r"(?:(CFM)_SGG|(RFM)_SGG_(RGN|NTN))_(\d{5})_(\d{3})\.shp$", re.I)


def digest(path: Path) -> str:
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def write_json(path: Path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")
    temp.replace(path)


def polygon_parts(geometry):
    if geometry.is_empty:
        return []
    if geometry.geom_type == "Polygon":
        return [geometry]
    if hasattr(geometry, "geoms"):
        return [p for child in geometry.geoms for p in polygon_parts(child)]
    return []


def polygonal(geometry):
    parts = polygon_parts(geometry)
    if not parts:
        return MultiPolygon([])
    return parts[0] if len(parts) == 1 else MultiPolygon(parts)


def read_shp_polygon(shp):
    """Assemble ESRI clockwise shells / counter-clockwise holes using an RTree.

    Avoids PyShp's interior sample-point heuristic, which fails on near-collinear
    source holes. Entire-hole containment also handles nested islands correctly.
    """
    cuts = list(shp.parts) + [len(shp.points)]
    shells, holes = [], []
    warnings = {}
    for start, end in zip(cuts, cuts[1:]):
        coords = shp.points[start:end]
        if len(coords) < 4 or coords[0] != coords[-1]:
            raise ValueError("Unclosed or undersized SHP polygon ring")
        if LinearRing(coords).is_ccw:
            holes.append(coords)
        else:
            shells.append(coords)
    if not shells:
        warnings["all_rings_counterclockwise_promoted_to_exteriors"] = len(holes)
        shells, holes = holes, []
    if not holes:
        polygons = [Polygon(ring) for ring in shells]
        return (polygons[0] if len(polygons) == 1 else MultiPolygon(polygons)), warnings
    polygons = [Polygon(ring) for ring in shells]
    containment = [p if p.is_valid else shapely.make_valid(p) for p in polygons]
    tree = shapely.STRtree(containment)
    groups = [[] for _ in shells]
    orphaned = []
    for hole in holes:
        geometry = Polygon(hole)
        test = geometry if geometry.is_valid else shapely.make_valid(geometry)
        candidates = tree.query(test, predicate="covered_by").tolist()
        if not candidates:
            # Allow only sub-micrometre numerical boundary displacement.
            nearby = tree.query(test.buffer(1e-7)).tolist()
            candidates = [i for i in nearby if containment[i].buffer(1e-7).covers(test)]
            if candidates:
                warnings["holes_assigned_with_1e_7_m_boundary_tolerance"] = warnings.get(
                    "holes_assigned_with_1e_7_m_boundary_tolerance", 0) + 1
        if candidates:
            parent = min(candidates, key=lambda i: polygons[i].area)
            groups[parent].append(hole)
        else:
            # Same documented recovery as PyShp, with an explicit audit trail.
            orphaned.append(hole)
    if orphaned:
        warnings["orphan_holes_promoted_to_exteriors"] = len(orphaned)
    assembled = [Polygon(shell, group) for shell, group in zip(shells, groups)]
    assembled.extend(Polygon(ring) for ring in orphaned)
    return (assembled[0] if len(assembled) == 1 else MultiPolygon(assembled)), warnings


class FeatureWriter:
    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.path = path
        self.temp = path.with_suffix(path.suffix + ".tmp")
        self.file = self.temp.open("w", encoding="utf-8", newline="\n")
        self.file.write('{"type":"FeatureCollection","features":[')
        self.count = self.vertices = self.holes = 0
        self.bbox = None

    def add(self, feature):
        if self.count:
            self.file.write(",")
        self.file.write(json.dumps(feature, ensure_ascii=False, separators=(",", ":"), allow_nan=False))
        b = feature["bbox"]
        if self.bbox is None:
            self.bbox = list(b)
        else:
            self.bbox = [min(self.bbox[0], b[0]), min(self.bbox[1], b[1]),
                         max(self.bbox[2], b[2]), max(self.bbox[3], b[3])]
        geom = shape(feature["geometry"])
        self.vertices += int(shapely.get_num_coordinates(geom))
        self.holes += sum(len(p.interiors) for p in polygon_parts(geom))
        self.count += 1

    def finish(self):
        self.file.write("]")
        if self.bbox is not None:
            self.file.write(',"bbox":' + json.dumps(self.bbox, separators=(",", ":")))
        self.file.write("}")
        self.file.close()
        self.temp.replace(self.path)
        zipped = self.path.with_suffix(self.path.suffix + ".gz")
        with self.path.open("rb") as source, zipped.open("wb") as raw:
            with gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0) as dest:
                while chunk := source.read(1024 * 1024):
                    dest.write(chunk)
        return {"file": self.path.name, "feature_count": self.count, "vertices": self.vertices,
                "holes": self.holes, "bbox": self.bbox, "bytes": self.path.stat().st_size,
                "gzip_bytes": zipped.stat().st_size, "sha256": digest(self.path),
                "gzip_sha256": digest(zipped)}


def feature(fid, geometry, properties):
    # Rounding a very thin polygon can reverse winding while remaining valid.
    # Enforce GeoJSON winding after the final coordinate-changing operation.
    geometry = shapely.orient_polygons(geometry)
    return {"type": "Feature", "id": fid, "bbox": list(geometry.bounds),
            "properties": properties, "geometry": mapping(geometry)}


def convert_layer(archive: Path, source_root: Path, output: Path, tolerance_m: float) -> dict | None:
    with ZipFile(archive) as z:
        names = [n for n in z.namelist() if n.lower().endswith(".shp")]
        if not names:
            return None  # Image-only archives are accounted for by build_dataset.
        if len(names) != 1:
            raise ValueError(f"Expected exactly one SHP: {archive}")
        member = names[0]
        match = SOURCE_PATTERN.fullmatch(Path(member).name)
        if not match:
            raise ValueError(f"Unrecognized SHP name: {member}")
        cfm, _, river, district, period_text = match.groups()
        kind = "urban" if cfm else {"RGN": "local_river", "NTN": "national_river"}[river.upper()]
        period = int(period_text)
        if district not in DISTRICTS or period not in {30, 50, 80, 100, 200, 500}:
            raise ValueError(f"Unsupported source classification: {member}")
        layer_id = f"{kind}_{district}_{period:03d}"
        state_file = output / "build_state" / (layer_id + ".json")
        source_sha = digest(archive)
        signature = {"builder_version": "1.5", "source_sha256": source_sha, "tolerance_m": tolerance_m,
                     "display_decimal_places": 7, "shapely": shapely.__version__,
                     "pyproj": pyproj.__version__, "pyshp": shapefile.__version__}
        if state_file.is_file():
            previous = json.loads(state_file.read_text(encoding="utf-8"))
            if previous.get("build_signature") == signature:
                assets = [(output / variant / (layer_id + ".geojson"), previous[variant])
                          for variant in ("full", "display")]
                if all(p.is_file() and digest(p) == m["sha256"] and
                       p.with_suffix(p.suffix + ".gz").is_file() and
                       digest(p.with_suffix(p.suffix + ".gz")) == m["gzip_sha256"] for p, m in assets):
                    print(f"reuse {layer_id}", flush=True)
                    return previous
        stem = member[:-4]
        crs = CRS.from_wkt(z.read(stem + ".prj").decode("utf-8-sig"))
        # Simplification tolerance is in metres. Never silently treat degrees as metres.
        if not crs.is_projected or any(abs(axis.unit_conversion_factor - 1) > 1e-12 for axis in crs.axis_info[:2]):
            raise ValueError(f"Source must be projected in metres: {member}")
        to_wgs = Transformer.from_crs(crs, "EPSG:4326", always_xy=True)
        to_source = Transformer.from_crs("EPSG:4326", crs, always_xy=True)
        encoding = z.read(stem + ".cpg").decode("ascii").strip() if stem + ".cpg" in z.namelist() else "utf-8"
        reader = shapefile.Reader(shp=io.BytesIO(z.read(member)), shx=io.BytesIO(z.read(stem + ".shx")),
                                  dbf=io.BytesIO(z.read(stem + ".dbf")), encoding=encoding)
        full = FeatureWriter(output / "full" / (layer_id + ".geojson"))
        display = FeatureWriter(output / "display" / (layer_id + ".geojson"))
        null_records, repairs, projection_repairs, display_projection_repairs, precision_fallbacks = [], [], [], [], 0
        numerical_degeneracies = []
        simplification_fallbacks = []
        ring_assembly_warnings = []
        total_source_area = total_display_area = difference_area = 0.0
        max_roundtrip_error = 0.0
        records = []
        for number, sr in enumerate(reader.iterShapeRecords(), start=1):
            print(f"converting {layer_id} record {number}/{reader.numRecords}", flush=True)
            attrs = sr.record.as_dict()
            if str(attrs["SGG_CD"]) != district or int(attrs["FLDLV_FREQ"]) != period:
                raise ValueError(f"Filename and source attributes disagree: {member} record {number}")
            if sr.shape.shapeType == shapefile.NULL:
                null_records.append({"source_record": number, "source_attributes": attrs})
                continue
            if sr.shape.shapeType not in {shapefile.POLYGON, shapefile.POLYGONM, shapefile.POLYGONZ}:
                raise ValueError(f"Expected polygon: {member} record {number}")
            raw_geometry, assembly_warnings = read_shp_polygon(sr.shape)
            if assembly_warnings:
                ring_assembly_warnings.append({"source_record": number, **assembly_warnings})
            source = raw_geometry
            if not source.is_valid:
                repaired = shapely.make_valid(source)
                source = polygonal(repaired)
                repairs.append({"source_record": number, "reason": shapely.is_valid_reason(raw_geometry),
                                "source_area_m2": raw_geometry.area, "repaired_area_m2": source.area,
                                "make_valid_result_type": repaired.geom_type})
            if source.is_empty or not source.is_valid:
                raise ValueError(f"Non-null record has no valid polygon: {member} record {number}")
            record_id = f"{layer_id}:r{number}"
            props = {"layer_id": layer_id, "flood_type": kind, "return_period_years": period,
                     "district_code": district, "depth_code": attrs["SEG_CODE"], "source_record": number,
                     "source_attributes": attrs}
            geo = shapely.orient_polygons(transform(to_wgs.transform, source))
            if not geo.is_valid:
                # A nonlinear projection can introduce tiny crossings at shared
                # collinear component boundaries. Record any normalization.
                reason = shapely.is_valid_reason(geo)
                geo = shapely.orient_polygons(polygonal(shapely.make_valid(geo)))
                restored = transform(to_source.transform, geo)
                if not restored.is_valid:
                    restored = polygonal(shapely.make_valid(restored))
                change = shapely.symmetric_difference(source, restored, grid_size=1e-6).area
                if change > max(0.01, source.area * 1e-5):
                    raise ValueError(f"Projection repair changes too much area: {record_id}: {change}")
                projection_repairs.append({"source_record": number, "reason": reason,
                                           "symmetric_difference_m2": change})
            if geo.is_empty or not geo.is_valid:
                raise ValueError(f"Invalid WGS84 geometry: {record_id}")
            full.add(feature(record_id, geo, props))
            print(f"validated full {record_id}; building display polygons", flush=True)
            # Independent round-trip check of first / middle / last source vertices.
            coords = shapely.get_coordinates(source)
            probes = coords[[0, len(coords) // 2, -1]]
            back = to_source.transform(*to_wgs.transform(probes[:, 0], probes[:, 1]))
            error = float(np.max(np.hypot(back[0] - probes[:, 0], back[1] - probes[:, 1])))
            max_roundtrip_error = max(max_roundtrip_error, error)
            record_area, record_diff, polygon_count = 0.0, 0.0, 0
            for part_number, part in enumerate(polygon_parts(source), start=1):
                simplified = part.simplify(tolerance_m, preserve_topology=True)
                projected_geo = shapely.orient_polygons(transform(to_wgs.transform, simplified))
                if not projected_geo.is_valid:
                    reason = shapely.is_valid_reason(projected_geo)
                    projected_geo = shapely.orient_polygons(polygonal(shapely.make_valid(projected_geo)))
                    restored = transform(to_source.transform, projected_geo)
                    change = shapely.symmetric_difference(simplified, shapely.make_valid(restored), grid_size=1e-6).area
                    if change > max(0.01, simplified.area * 1e-5):
                        raise ValueError(f"Display projection repair changes too much area: {record_id}:{part_number}")
                    display_projection_repairs.append({"source_record": number, "part": part_number,
                                                       "reason": reason, "symmetric_difference_m2": change})
                pieces = polygon_parts(projected_geo)
                if not pieces and part.area > 1e-6:
                    # A topologically valid simplified sliver can have almost
                    # zero area. Retain the unsimplified source component when
                    # it cannot survive the geographic coordinate transform.
                    fallback = shapely.orient_polygons(transform(to_wgs.transform, part))
                    if not fallback.is_valid:
                        fallback = shapely.orient_polygons(polygonal(shapely.make_valid(fallback)))
                    pieces = polygon_parts(fallback)
                    if pieces:
                        simplification_fallbacks.append({"source_record": number, "part": part_number,
                            "source_area_m2": part.area,
                            "reason": "retained unsimplified polygon after simplified geometry collapsed in projection"})
                if not pieces:
                    if part.area <= 1e-6:
                        # Some source rings differ by ~1e-10m in one vertex and
                        # become a line at WGS84 double precision. Account for
                        # these numerical degeneracies; never discard usable areas.
                        numerical_degeneracies.append({"source_record": number, "part": part_number,
                            "source_area_m2": part.area, "reason": "polygon collapsed to line at WGS84 double precision"})
                        record_diff += part.area
                        continue
                    raise ValueError(f"Projection lost a polygon: {record_id}:{part_number}")
                restored_parts = []
                for piece_number, piece in enumerate(pieces, start=1):
                    rounded = shapely.transform(piece, lambda coordinates: np.round(coordinates, 7))
                    if (rounded.is_empty or not rounded.is_valid or len(rounded.interiors) != len(piece.interiors)):
                        rounded = piece
                        precision_fallbacks += 1
                    if not rounded.is_valid or rounded.is_empty:
                        raise ValueError(f"Invalid display polygon: {record_id}:{part_number}")
                    if not (126 < rounded.bounds[0] < rounded.bounds[2] < 128 and
                            36 < rounded.bounds[1] < rounded.bounds[3] < 39):
                        raise ValueError(f"Coordinates outside the expected Suwon region: {record_id}")
                    area_geometry = transform(to_source.transform, rounded)
                    # Reverse projection can reintroduce a microscopic touching-boundary issue.
                    if not area_geometry.is_valid:
                        area_geometry = polygonal(shapely.make_valid(area_geometry))
                    restored_parts.extend(polygon_parts(area_geometry))
                    suffix = f":s{piece_number}" if len(pieces) > 1 else ""
                    display.add(feature(f"{record_id}:p{part_number}{suffix}", rounded, props))
                    polygon_count += 1
                area_geometry = polygonal(shapely.make_valid(MultiPolygon(restored_parts)))
                record_area += area_geometry.area
                record_diff += shapely.symmetric_difference(part, area_geometry, grid_size=1e-6).area
            total_source_area += source.area
            total_display_area += record_area
            difference_area += record_diff
            records.append({"source_record": number, "depth_code": attrs["SEG_CODE"],
                            "polygon_count": polygon_count, "source_area_m2": source.area,
                            "display_area_m2": record_area, "symmetric_difference_m2": record_diff})
        reader.close()
        full_meta, display_meta = full.finish(), display.finish()
        for variant, metadata in (("full", full_meta), ("display", display_meta)):
            metadata["file"] = f"{variant}/{layer_id}.geojson"
        result = {"layer_id": layer_id, "flood_type": kind, "flood_type_label": LABELS[kind],
                  "return_period_years": period, "district_code": district, "district_name": DISTRICTS[district],
                  "rain_duration_hours": None, "source_archive": archive.relative_to(source_root).as_posix(),
                  "source_shp": member, "source_crs": crs.to_string(), "source_crs_wkt": crs.to_wkt(),
                  "source_record_count": reader.numRecords, "null_records": null_records,
                  "geometry_repairs": repairs, "projection_repairs": projection_repairs,
                  "display_projection_repairs": display_projection_repairs,
                  "numerical_degeneracies": numerical_degeneracies,
                  "simplification_fallbacks": simplification_fallbacks,
                  "ring_assembly_warnings": ring_assembly_warnings,
                  "area_check_grid_size_m": 1e-6,
                  "precision_fallbacks": precision_fallbacks,
                  "source_area_m2": total_source_area, "display_area_m2": total_display_area,
                  "symmetric_difference_m2": difference_area,
                  "symmetric_difference_ratio": difference_area / total_source_area if total_source_area else 0,
                  "max_roundtrip_error_m": max_roundtrip_error, "records": records,
                  "build_signature": signature, "full": full_meta, "display": display_meta}
        write_json(state_file, result)
        print(f"built {layer_id}: {display.count} polygons, {display_meta['bytes']} bytes", flush=True)
        return result


def build_index(output: Path, layers: list[dict], version: str, merged: dict):
    temp = output / "overlay.building.sqlite"
    if temp.exists():
        temp.unlink()  # A known, single intermediate file; never the serving index.
    with closing(sqlite3.connect(temp)) as conn, conn:
        conn.executescript("""
            CREATE TABLE metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL);
            CREATE TABLE features (fid INTEGER PRIMARY KEY, feature_id TEXT UNIQUE NOT NULL,
                layer_id TEXT NOT NULL, flood_type TEXT NOT NULL, return_period INTEGER NOT NULL,
                district_code TEXT NOT NULL, geojson BLOB NOT NULL, json_bytes INTEGER NOT NULL,
                minx REAL NOT NULL, maxx REAL NOT NULL, miny REAL NOT NULL, maxy REAL NOT NULL);
            CREATE VIRTUAL TABLE feature_bounds USING rtree(fid,minx,maxx,miny,maxy);
            CREATE INDEX features_filters ON features(flood_type,return_period,district_code);
        """)
        conn.execute("INSERT INTO metadata VALUES ('dataset_version',?)", (version,))
        conn.execute("INSERT INTO metadata VALUES ('feature_encoding','zlib_utf8')")
        conn.executescript("""
            CREATE TABLE merged_features (fid INTEGER PRIMARY KEY, feature_id TEXT UNIQUE NOT NULL,
                layer_id TEXT NOT NULL, flood_type TEXT NOT NULL, return_period INTEGER NOT NULL,
                district_code TEXT NOT NULL, geojson BLOB NOT NULL, json_bytes INTEGER NOT NULL,
                minx REAL NOT NULL, maxx REAL NOT NULL, miny REAL NOT NULL, maxy REAL NOT NULL);
            CREATE VIRTUAL TABLE merged_bounds USING rtree(fid,minx,maxx,miny,maxy);
        """)
        fid = 0
        for layer in layers:
            page = json.loads((output / layer["display"]["file"]).read_text(encoding="utf-8"))
            for item in page["features"]:
                fid += 1
                w, s, e, n = item["bbox"]
                encoded = json.dumps(item, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
                conn.execute("INSERT INTO features VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", (
                    fid, item["id"], layer["layer_id"], layer["flood_type"], layer["return_period_years"],
                    layer["district_code"], zlib.compress(encoded, level=6), len(encoded), w, e, s, n))
                conn.execute("INSERT INTO feature_bounds VALUES (?,?,?,?,?)", (fid, w, e, s, n))
            del page
        page = json.loads((output / merged['display']['file']).read_text(encoding='utf-8'))
        for merged_fid, item in enumerate(page['features'], start=1):
            w, s, e, n = item['bbox']
            encoded = json.dumps(item, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
            conn.execute('INSERT INTO merged_features VALUES (?,?,?,?,?,?,?,?,?,?,?,?)', (
                merged_fid, item['id'], merged['layer_id'], 'merged', 0, '',
                zlib.compress(encoded, level=6), len(encoded), w, e, s, n))
            conn.execute('INSERT INTO merged_bounds VALUES (?,?,?,?,?)', (merged_fid, w, e, s, n))
        del page
        if conn.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
            raise RuntimeError("Spatial index integrity check failed")
    temp.replace(output / "overlay.sqlite")
    return {"file": "overlay.sqlite", "encoding": "zlib_utf8", "feature_count": fid,
            "merged_feature_count": merged['display']['feature_count'], "bytes": (output / "overlay.sqlite").stat().st_size,
            "sha256": digest(output / "overlay.sqlite")}


def build_dataset(source_root: Path, output: Path, tolerance_m: float = 2.0):
    source_root, output = source_root.resolve(), output.resolve()
    if not source_root.is_dir():
        raise FileNotFoundError(source_root)
    if not math.isfinite(tolerance_m) or not 0 <= tolerance_m <= 20:
        raise ValueError("tolerance_m must be between 0 and 20 metres")
    layers, images = [], []
    for archive in sorted(source_root.rglob("*.zip")):
        layer = convert_layer(archive, source_root, output, tolerance_m)
        if layer is None:
            images.append(archive.relative_to(source_root).as_posix())
        else:
            layers.append(layer)
    if not layers or len({x["layer_id"] for x in layers}) != len(layers):
        raise ValueError("No layers, or duplicate layer IDs")
    layers.sort(key=lambda x: x["layer_id"])
    from .merged import build_merged
    merged = build_merged(output, layers, tolerance_m)
    version = hashlib.sha256(json.dumps({'layers': [(x["layer_id"], x["build_signature"]) for x in layers],
                                        'merged': merged['build_signature']},
                                       sort_keys=True).encode()).hexdigest()[:20]
    index_meta = build_index(output, layers, version, merged)
    coverage = [{"flood_type": kind, "district_code": district, "district_name": district_name,
                 "available_return_periods": sorted(x["return_period_years"] for x in layers
                     if x["flood_type"] == kind and x["district_code"] == district),
                 "status": "provided" if any(x["flood_type"] == kind and x["district_code"] == district for x in layers)
                           else "not_provided"}
                for kind in sorted(LABELS) for district, district_name in DISTRICTS.items()]
    catalog = {"schema_version": "1.1", "dataset_version": version, "purpose": "map_display_only",
               "default_view": "merged", "merged": merged,
               "coordinate_reference_system": "WGS84 / EPSG:4326", "coordinate_order": "longitude,latitude",
               "display_simplification_tolerance_m": tolerance_m, "display_decimal_places": 7,
               "source_origin": "Existing ParkCast flood-map SHP archives (no new download)",
               "notes": ["Model scenario footprints; not real-time flood observations or event history.",
                         "Missing source combinations mean not provided, not safe or no flood.",
                         "Rainfall duration is unspecified in these source attributes.",
                         "Depth SEG_CODE is preserved verbatim; numeric depth thresholds are not inferred.",
                         "Display simplification can shift boundaries; do not use it for parking risk decisions."],
               "coverage": coverage, "layers": layers, "ignored_image_archives": images, "index": index_meta}
    # Catalog is the completion marker. Deploy only a finished output directory.
    write_json(output / "catalog.json", catalog)
    (output / ".gitignore").write_text("!overlay.sqlite\n", encoding="utf-8")
    summary = {"dataset_version": version, "layer_count": len(layers),
               "default_view": "merged", "merged_polygon_count": merged['display']['feature_count'],
               "merged_display_bytes": merged['display']['bytes'],
               "merged_display_gzip_bytes": merged['display']['gzip_bytes'],
               "display_polygon_count": index_meta["feature_count"],
               "source_record_count": sum(x["source_record_count"] for x in layers),
               "null_record_count": sum(len(x["null_records"]) for x in layers),
               "repaired_record_count": sum(len(x["geometry_repairs"]) for x in layers),
               "projection_repaired_record_count": sum(len(x["projection_repairs"]) for x in layers),
               "display_projection_repaired_polygon_count": sum(len(x["display_projection_repairs"]) for x in layers),
               "numerically_degenerate_polygon_count": sum(len(x["numerical_degeneracies"]) for x in layers),
               "numerically_degenerate_total_area_m2": sum(p["source_area_m2"] for x in layers for p in x["numerical_degeneracies"]),
               "simplification_fallback_polygon_count": sum(len(x.get("simplification_fallbacks", [])) for x in layers),
               "full_bytes": sum(x["full"]["bytes"] for x in layers),
               "display_bytes": sum(x["display"]["bytes"] for x in layers),
               "full_vertices": sum(x["full"]["vertices"] for x in layers),
               "display_vertices": sum(x["display"]["vertices"] for x in layers),
               "display_gzip_bytes": sum(x["display"]["gzip_bytes"] for x in layers),
               "max_roundtrip_error_m": max(x["max_roundtrip_error_m"] for x in layers),
               "source_area_m2": sum(x["source_area_m2"] for x in layers),
               "symmetric_difference_m2": sum(x["symmetric_difference_m2"] for x in layers),
               "max_layer_symmetric_difference_ratio": max(x["symmetric_difference_ratio"] for x in layers)}
    write_json(output / "BUILD_REPORT.json", summary)
    print(json.dumps(summary), flush=True)
    return catalog
