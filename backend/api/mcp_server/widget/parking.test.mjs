// 위젯 화면 로직 테스트. 실행: node --test backend/api/mcp_server/widget/
// parking.html의 <script>를 DOM 없이 불러와 view(data, ui)가 만드는 HTML 문자열을 검사한다.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";

const html = readFileSync(new URL("./parking.html", import.meta.url), "utf8");
const script = html.match(/<script>([\s\S]*)<\/script>/)[1];
const ctx = {};
vm.runInNewContext(script, ctx);
const { view } = ctx;

const rec = (rank, extra = {}) => ({
  rank, parking_id: rank, name: `주차장${rank}`, fee_per_hour_won: 1800,
  driving_time_min: 5.1, walking_distance_m: 1192, route_is_estimate: true, lat: 37, lng: 127, ...extra,
});
const base = (extra = {}) => ({
  destination: { name: "화서시장", lat: 37, lng: 127 },
  simulated_rain: false,
  recommendations: [1, 2, 3, 4, 5].map((i) => rec(i)),
  excluded: [],
  not_evaluated: { count: 0, names: [] },
  rain_warning: { level: "none", text: "현재 수원 호우특보 없음" },
  notes: [],
  disclaimer: "고지문 전문",
  ...extra,
});
const ui = (extra = {}) => ({ mode: "list", showAll: false, exOpen: false, neOpen: false, notesOpen: false, notesAll: false, ...extra });

test("제목은 목적지 이름, 배지는 호우특보 상태", () => {
  const out = view(base(), ui());
  assert.match(out, /화서시장 인근 주차장/);
  assert.match(out, /호우특보 없음/);
  assert.match(view(base({ rain_warning: { level: "advisory", text: "수원 호우주의보 발효 중" } }), ui()), /수원 호우주의보 발효 중/);
});

test("시연용 호우면 실제 기상이 아니라고 표시", () => {
  assert.match(view(base({ simulated_rain: true }), ui()), /시연용 호우 · 실제 기상 아님/);
});

test("추천은 기본 3곳, 더보기로 5곳", () => {
  const folded = view(base(), ui());
  assert.equal((folded.match(/data-act="detail"/g) || []).length, 3);
  assert.match(folded, /더보기 · 추천 5곳/);
  const open = view(base(), ui({ showAll: true }));
  assert.equal((open.match(/data-act="detail"/g) || []).length, 5);
  assert.match(open, /접기/);
});

test("3곳 이하면 더보기 없음", () => {
  assert.doesNotMatch(view(base({ recommendations: [rec(1)] }), ui()), /더보기/);
});

test("요금·운전·도보 한 줄, 추정값이면 '추정'", () => {
  assert.match(view(base(), ui()), /1,800원\/시간 · 운전 5.1분 추정 · 도보 1,192m 추정/);
  const exact = base({ recommendations: [rec(1, { route_is_estimate: false })] });
  assert.match(view(exact, ui()), /운전 5.1분 · 도보 1,192m/);
});

test("카드에 주의 문구를 넣지 않음", () => {
  const r = base({ recommendations: [rec(1, { caution: "주의 문구" })] });
  assert.doesNotMatch(view(r, ui()), /주의 문구/);
});

test("제외 1곳은 이름과 사유를 바로 표시", () => {
  const out = view(base({ excluded: [{ name: "A주차장", reason: "침수지도 포함" }] }), ui());
  assert.match(out, /제외 1곳 · A주차장/);
  assert.match(out, /침수지도 포함/);
});

test("제외 여러 곳은 건수와 전체 보기, 펼치면 사유", () => {
  const ex = [{ name: "A", reason: "사유A" }, { name: "B", reason: "사유B" }];
  const folded = view(base({ excluded: ex }), ui());
  assert.match(folded, /제외 2곳/);
  assert.match(folded, /전체 보기/);
  assert.doesNotMatch(folded, /사유A/);
  assert.match(view(base({ excluded: ex }), ui({ exOpen: true })), /사유A[\s\S]*사유B/);
});

test("평가하지 못함 0곳은 펼치기 없음, 1곳 이상은 펼치면 이름", () => {
  assert.doesNotMatch(view(base(), ui()), /평가하지 못함 0곳[^<]*<[^>]*>펼치기/);
  const ne = { count: 2, names: ["X", "Y"] };
  assert.match(view(base({ not_evaluated: ne }), ui()), /평가하지 못함 2곳/);
  assert.match(view(base({ not_evaluated: ne }), ui({ neOpen: true })), /X[\s\S]*Y/);
});

test("참고·가정은 비면 숨기고, 2개 넘으면 전체 보기", () => {
  assert.doesNotMatch(view(base(), ui()), /참고·가정/);
  const notes = ["n1", "n2", "n3"];
  const open = view(base({ notes }), ui({ notesOpen: true }));
  assert.match(open, /n1[\s\S]*n2/);
  assert.doesNotMatch(open, /n3/);
  assert.match(open, /전체 3개 보기/);
  assert.match(view(base({ notes }), ui({ notesOpen: true, notesAll: true })), /n3/);
});

test("고지문은 응답 값 그대로", () => {
  assert.match(view(base(), ui()), /고지문 전문/);
});

test("추천 0곳이면 안내 문구", () => {
  assert.match(view(base({ recommendations: [] }), ui()), /조건에 맞는 추천 주차장이 없습니다/);
});

test("오류 응답이면 오류 문구", () => {
  assert.match(view({ error: "추천 API 호출에 실패했습니다." }, ui()), /추천 API 호출에 실패했습니다/);
});

test("상세: 시설 형태 변환, 주차타워는 지상건물, 없는 값은 정보 없음", () => {
  const out = view(base(), ui({ mode: "map", selected: 1, detail: { address: "수원시 팔달구", capacity: 153, facility_type: "parking_tower" } }));
  assert.match(out, /추천 주차장 상세/);
  assert.match(out, /수원시 팔달구/);
  assert.match(out, /지상건물/);
  assert.match(out, /153대/);
  assert.match(view(base(), ui({ mode: "map", selected: 1, detail: {} })), /정보 없음/);
  assert.match(view(base(), ui({ mode: "map", selected: 1, detail: null })), /불러오는 중/);
});

test("상세는 새 화면이 아니라 지도 화면 오른쪽 칸에 뜬다", () => {
  const out = view(base(), ui({ mode: "map", selected: 2, detail: {} }));
  assert.match(out, /id="map"/);
  assert.match(out, /class="side">[\s\S]*추천 주차장 상세[\s\S]*주차장2/);
  assert.doesNotMatch(out, /data-act="detail"/);
  assert.match(out, /data-act="back">목록으로/);
  assert.doesNotMatch(view(base(), ui({ mode: "map" })), /추천 주차장 상세/);
});

test("주차장을 골라도 지도 주소는 그대로(지도를 다시 불러오지 않음)", () => {
  const src = (o) => view(base(), ui({ mode: "map", ...o })).match(/<iframe[^>]*src="([^"]*)"/)[1];
  assert.equal(src({ selected: 2 }), src({}));
});

test("지도 높이는 오른쪽 글 높이를 따른다(고정 높이 없음)", () => {
  const fs = html.match(/\.fs \{([^}]*)\}/)[1];
  assert.doesNotMatch(fs, /height:\s*\d/);
  assert.match(html, /\.mapwrap \{[^}]*min-height:\s*360px/);
  assert.doesNotMatch(html.match(/\.side \{([^}]*)\}/)[1], /overflow/);
});

test("지도 비교: 지도 영역과 이전 화면 버튼", () => {
  const out = view(base(), ui({ mode: "map" }));
  assert.match(out, /주차장 비교/);
  assert.match(out, /id="map"/);
  assert.match(out, /이전 화면/);
});

test("비 애니메이션: 특보나 시연용 호우면 지도 위에, 아니면 없음", () => {
  const map = ui({ mode: "map" });
  assert.doesNotMatch(view(base(), map), /class="rain/);
  assert.doesNotMatch(view(base({ rain_warning: { level: "unknown", text: "확인 못함" } }), map), /class="rain/);
  assert.match(view(base({ simulated_rain: true }), map), /class="rain heavy"/);
  assert.match(view(base({ rain_warning: { level: "warning", text: "경보" } }), map), /class="rain heavy"/);
  assert.match(view(base({ rain_warning: { level: "advisory", text: "주의보" } }), map), /class="rain light"/);
});

test("비 애니메이션은 지도 화면에서만, 지도 조작을 막지 않음", () => {
  assert.doesNotMatch(view(base({ simulated_rain: true }), ui()), /class="rain/);
  assert.match(html, /\.rain\s*\{[^}]*pointer-events:\s*none/);
});

test("움직임 줄이기 설정이면 빗줄기 애니메이션을 끈다", () => {
  assert.match(html, /prefers-reduced-motion:\s*reduce[\s\S]*\.rain i/);
});

test("지도는 iframe(map.html)의 카카오맵 SDK, 키는 서버가 채운다", () => {
  const map = readFileSync(new URL("./map.html", import.meta.url), "utf8");
  assert.match(map, /dapi\.kakao\.com\/v2\/maps\/sdk\.js/);
  assert.match(map, /__KAKAO_JS_KEY__/);
  assert.match(script, /\/map-embed\?q=/);
  assert.doesNotMatch(html + map, /leaflet|openstreetmap/i);
});

test("고른 주차장은 지도 iframe에 순위를 보내 핀을 강조한다", () => {
  const map = readFileSync(new URL("./map.html", import.meta.url), "utf8");
  assert.match(script, /postMessage\(\{ sel:/);
  assert.match(map, /addEventListener\("message"/);
  assert.match(map, /\.pin\.on/);
});

test("다크 모드 색상이 있고, ChatGPT의 theme 값을 따른다", () => {
  assert.match(html, /\[data-theme="dark"\]\s*\{[^}]*--bg:/);
  assert.match(script, /dataset\.theme\s*=\s*window\.openai\.theme/);
});

test("응답 문자열은 HTML로 해석하지 않음", () => {
  const out = view(base({ recommendations: [rec(1, { name: "<b>x</b>" })] }), ui());
  assert.match(out, /&lt;b&gt;x&lt;\/b&gt;/);
});
