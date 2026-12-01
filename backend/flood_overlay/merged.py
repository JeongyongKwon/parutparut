"""Build the default, dissolved union of every provided flood scenario."""

import json
from pathlib import Path

import pyproj
import shapely
from pyproj import Transformer
from shapely.geometry import shape
from shapely.ops import transform

from .build import FeatureWriter, digest, feature, polygon_parts, polygonal, write_json

MERGED_ID = 'all_flood_areas'
UNION_GRID_DEGREES = 1e-8  # About one millimetre around Suwon; topology precision only.


def dissolve(geometries):
    """All types, periods, depth classes and districts contribute to one union."""
    merged = polygonal(shapely.union_all(geometries, grid_size=UNION_GRID_DEGREES))
    if not merged.is_valid:
        merged = polygonal(shapely.make_valid(merged))
    if merged.is_empty or not merged.is_valid:
        raise ValueError('The merged flood area must contain valid polygons')
    return shapely.orient_polygons(merged)


def build_merged(output: Path, layers: list[dict], tolerance_m: float) -> dict:
    signature = dict(builder_version='merged-1', union_grid_degrees=UNION_GRID_DEGREES,
                     tolerance_m=tolerance_m, shapely=shapely.__version__, pyproj=pyproj.__version__,
                     source_full_sha256=[(x['layer_id'], x['full']['sha256']) for x in layers])
    state_file = output / 'build_state' / 'merged.json'
    if state_file.is_file():
        previous = json.loads(state_file.read_text(encoding='utf-8'))
        # JSON represents the signature's source tuples as lists.
        if previous['build_signature'] == json.loads(json.dumps(signature)):
            if all((output / previous[v]['file']).is_file()
                   and digest(output / previous[v]['file']) == previous[v]['sha256']
                   and (output / (previous[v]['file'] + '.gz')).is_file()
                   and digest(output / (previous[v]['file'] + '.gz')) == previous[v]['gzip_sha256']
                   for v in ('full', 'display')):
                print('reuse merged flood area', flush=True)
                return previous
    layer_unions = []
    for number, layer in enumerate(layers, start=1):
        path = output / layer['full']['file']
        if digest(path) != layer['full']['sha256']:
            raise ValueError(f'Source GeoJSON hash mismatch: {path}')
        collection = json.loads(path.read_text(encoding='utf-8'))
        geometries = [shape(x['geometry']) for x in collection['features']]
        if geometries:
            layer_unions.append(dissolve(geometries))
        del collection, geometries
        print(f'merged input {number}/{len(layers)}: {layer["layer_id"]}', flush=True)
    merged = dissolve(layer_unions)
    del layer_unions
    print('dissolved all scenarios; simplifying merged display area', flush=True)
    to_m = Transformer.from_crs(4326, 5186, always_xy=True)
    to_wgs = Transformer.from_crs(5186, 4326, always_xy=True)
    metres = polygonal(shapely.make_valid(transform(to_m.transform, merged)))
    simplified = metres.simplify(tolerance_m, preserve_topology=True)
    display = polygonal(shapely.make_valid(transform(to_wgs.transform, simplified)))
    display = shapely.orient_polygons(display)
    if display.is_empty or not display.is_valid:
        raise ValueError('Invalid merged display area')
    properties = dict(layer_id=MERGED_ID, flood_type='merged', view_mode='merged',
                      label='침수예상 영역(전체 시나리오 통합)', source_layer_count=len(layers),
                      scope='all_provided_types_periods_districts', purpose='map_display_only')
    metadata = {}
    for variant, geometry in (('full', merged), ('display', display)):
        writer = FeatureWriter(output / 'merged' / (variant + '.geojson'))
        # Separate islands are still one logical union; holes stay attached.
        for number, part in enumerate(polygon_parts(shapely.normalize(geometry)), start=1):
            writer.add(feature(f'{MERGED_ID}:{variant}:p{number}', part, properties))
        metadata[variant] = writer.finish()
        metadata[variant]['file'] = f'merged/{variant}.geojson'
    result = dict(layer_id=MERGED_ID, flood_type='merged', label=properties['label'],
                  source_layer_ids=[x['layer_id'] for x in layers], source_layer_count=len(layers),
                  source_variant='full', operation='geometric_union',
                  union_grid_degrees=UNION_GRID_DEGREES, simplification_tolerance_m=tolerance_m,
                  source_union_area_m2=metres.area, display_area_m2=simplified.area,
                  build_signature=signature, **metadata)
    write_json(state_file, result)
    print(f'built merged area: {metadata["display"]["feature_count"]} polygons', flush=True)
    return result
