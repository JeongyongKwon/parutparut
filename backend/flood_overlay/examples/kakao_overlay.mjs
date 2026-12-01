// Reference only. No frontend application files are changed or registered.
// Default: one dissolved union of every provided scenario. Requery on map 'idle'.

export async function fetchFloodFeatures({
  endpoint, bounds, mode = 'auto', floodType, returnPeriod,
  signal, maxFeatures = 8000, fetchImpl = fetch,
}) {
  const features = [];
  let offset = 0;
  let version;
  let metadata;
  do {
    const url = new URL(endpoint, window.location.href);
    url.searchParams.set("bbox", bounds.join(","));
    url.searchParams.set('mode', mode);
    if (floodType !== undefined) url.searchParams.set("flood_type", floodType);
    if (returnPeriod !== undefined) url.searchParams.set("return_period", String(returnPeriod));
    url.searchParams.set("limit", "2000");
    url.searchParams.set("offset", String(offset));
    const response = await fetchImpl(url, { signal });
    if (!response.ok) throw new Error(`침수지도 요청 실패 (${response.status})`);
    const page = await response.json();
    if (version && page.meta.dataset_version !== version) {
      throw new Error("지도 데이터 버전이 바뀌었습니다. 처음부터 다시 요청해 주세요.");
    }
    version = page.meta.dataset_version;
    metadata = {dataset_version: version, view_mode: page.meta.view_mode,
      label: page.meta.label, source_layer_count: page.meta.source_layer_count};
    features.push(...page.features);
    if (features.length > maxFeatures) {
      throw new Error("표시할 침수 영역이 많습니다. 지도를 확대해 주세요.");
    }
    const next = page.meta.next_offset;
    if (next !== null && (!Number.isInteger(next) || next <= offset)) {
      throw new Error("침수지도 페이지 응답이 올바르지 않습니다.");
    }
    offset = next;
  } while (offset !== null);
  return { type: "FeatureCollection", features, meta: metadata };
}

export function drawFloodFeatures({ kakao, map, collection }) {
  const overlays = [];
  const colors = { merged: '#2563eb', urban: "#2563eb", local_river: "#ea580c", national_river: "#7c3aed" };
  try {
    for (const feature of collection.features) {
      const geometry = feature.geometry;
      const polygons = geometry.type === "Polygon" ? [geometry.coordinates]
        : geometry.type === "MultiPolygon" ? geometry.coordinates : [];
      for (const rings of polygons) {
        // Retain ALL rings: first exterior, remaining rings are holes.
        const path = rings.map(ring => ring.map(([lng, lat]) => new kakao.maps.LatLng(lat, lng)));
        const color = colors[feature.properties.flood_type] ?? "#64748b";
        const polygon = new kakao.maps.Polygon({
          path, strokeWeight: 1, strokeColor: color,
          strokeOpacity: feature.properties.flood_type === 'merged' ? 0 : 0.5,
          fillColor: color, fillOpacity: 0.25,
        });
        polygon.setMap(map);
        overlays.push(polygon);
      }
    }
  } catch (error) {
    overlays.forEach(polygon => polygon.setMap(null));
    throw error;
  }
  return () => overlays.forEach(polygon => polygon.setMap(null));
}
