"use client";

import { useMemo, useState } from "react";

type Parking = {
  id: number;
  name: string;
  distance: string;
  walking: number;
  price: number;
  description: string;
  risk: string;
};

const parkingData: Parking[] = [
  {
    id: 1,
    name: "팔달구 공영주차장 A",
    distance: "350m",
    walking: 5,
    price: 3000,
    description: "목적지와 가까운 주차장",
    risk: "위험정보 반영 후보",
  },
  {
    id: 2,
    name: "팔달구 공영주차장 B",
    distance: "520m",
    walking: 7,
    price: 2500,
    description: "요금 조건을 고려한 후보",
    risk: "위험정보 반영 후보",
  },
  {
    id: 3,
    name: "팔달구 공영주차장 C",
    distance: "700m",
    walking: 9,
    price: 4000,
    description: "도보 제한 내 대체 후보",
    risk: "위험정보 반영 후보",
  },
];

export default function Home() {
  const [destination, setDestination] = useState("");
  const [maxPrice, setMaxPrice] = useState("5000");
  const [walkLimit, setWalkLimit] = useState("10");
  const [searched, setSearched] = useState(false);
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const [showFeedback, setShowFeedback] = useState(false);
  const [message, setMessage] = useState("");

  const filteredParking = useMemo(() => {
    return parkingData.filter(
      (parking) =>
        parking.price <= Number(maxPrice) &&
        parking.walking <= Number(walkLimit),
    );
  }, [maxPrice, walkLimit]);

  const selectedParking = parkingData.find(
    (parking) => parking.id === selectedId,
  );

  function handleSearch() {
    if (!destination.trim()) {
      setMessage("목적지를 먼저 입력해 주세요.");
      return;
    }

    setSearched(true);
    setSelectedId(null);
    setShowFeedback(false);
    setMessage("");
  }

  function handleRetry() {
    setSelectedId(null);
    setShowFeedback(false);
    setMessage("기존 조건을 유지하여 대체 후보를 다시 확인합니다.");
  }

  return (
    <main className="min-h-screen bg-[#F7F9F6] text-[#24352B]">
      {/* Header */}
      <header className="border-b border-[#E5EBE5] bg-white">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-5 py-4">
          <a href="/" className="flex items-center gap-2">
            <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#E7F3E9] text-2xl text-[#24834C]">
              ♧
            </span>
            <span className="text-xl font-bold tracking-tight">파릇파릇</span>
          </a>

          <nav className="hidden items-center gap-8 text-sm text-gray-600 md:flex">
            <a href="#service" className="hover:text-green-700">
              서비스 소개
            </a>
            <a href="#recommend" className="hover:text-green-700">
              주차장 찾기
            </a>
            <a href="#guide" className="hover:text-green-700">
              이용 안내
            </a>
          </nav>

          <span className="rounded-full bg-[#EAF4EC] px-4 py-2 text-sm font-semibold text-[#267447]">
            수원시 팔달구
          </span>
        </div>
      </header>

      {/* Hero */}
      <section id="service" className="mx-auto max-w-7xl px-5 pb-10 pt-12">
        <div className="grid items-center gap-10 md:grid-cols-[1.1fr_0.9fr]">
          <div>
            <span className="mb-5 inline-flex rounded-full bg-[#E7F3E9] px-4 py-2 text-sm font-semibold text-[#267447]">
              Climate-adaptive Parking
            </span>

            <h1 className="text-4xl font-bold leading-tight tracking-tight md:text-5xl">
              주차할 곳을 찾고,
              <br />
              <span className="text-[#25834C]">
                위험은 한 번 더 살펴보세요.
              </span>
            </h1>

            <p className="mt-5 max-w-xl leading-7 text-gray-500">
              목적지 주변 주차장을 찾고, 호우 위험을 고려한 추천으로 더 나은
              주차 선택을 도와드립니다.
            </p>

            <div className="mt-7 flex flex-wrap gap-3 text-sm">
              <span className="rounded-full bg-white px-4 py-2 text-gray-600 shadow-sm">
                ✓ 호우 위험 후보 우선 제외
              </span>
              <span className="rounded-full bg-white px-4 py-2 text-gray-600 shadow-sm">
                ✓ 요금·거리 조건 비교
              </span>
              <span className="rounded-full bg-white px-4 py-2 text-gray-600 shadow-sm">
                ✓ 이용 실패 시 재추천
              </span>
            </div>
          </div>

          <div className="relative overflow-hidden rounded-3xl bg-[#DCECE0] p-8">
            <div className="absolute -right-8 -top-8 h-48 w-48 rounded-full bg-[#C4E1CB]" />
            <div className="absolute -bottom-12 -left-8 h-48 w-48 rounded-full bg-[#C9E4D0]" />

            <div className="relative">
              <div className="text-sm font-semibold text-[#34734B]">
                PARUTPARUT
              </div>
              <div className="mt-5 text-3xl font-bold leading-snug text-[#245B38]">
                위험을 먼저 살피고
                <br />
                조건에 맞는 곳을 찾다
              </div>
              <div className="mt-8 rounded-2xl bg-white/80 p-5 backdrop-blur">
                <div className="flex items-center gap-3">
                  <span className="text-3xl">🌧️</span>
                  <div>
                    <div className="font-bold text-[#285C3A]">
                      호우 대응 주차 추천
                    </div>
                    <div className="mt-1 text-sm text-gray-500">
                      위험 후보 제외 후 조건별 탐색
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Search */}
      <section className="mx-auto max-w-7xl px-5">
        <div className="rounded-3xl bg-white p-6 shadow-sm md:p-8">
          <div className="mb-6">
            <h2 className="text-2xl font-bold">어디로 이동하시나요?</h2>
            <p className="mt-2 text-sm text-gray-500">
              목적지와 주차 조건을 입력해 주세요.
            </p>
          </div>

          <div className="grid gap-4 md:grid-cols-[2fr_1fr_1fr_auto]">
            <label className="block">
              <span className="mb-2 block text-sm font-semibold">목적지</span>
              <input
                value={destination}
                onChange={(e) => setDestination(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === "Enter") handleSearch();
                }}
                placeholder="예: 화성행궁"
                className="w-full rounded-xl border border-gray-200 bg-[#FAFBFA] px-4 py-4 outline-none transition focus:border-green-600 focus:ring-2 focus:ring-green-100"
              />
            </label>

            <label className="block">
              <span className="mb-2 block text-sm font-semibold">
                요금 상한
              </span>
              <select
                value={maxPrice}
                onChange={(e) => setMaxPrice(e.target.value)}
                className="w-full rounded-xl border border-gray-200 bg-[#FAFBFA] px-4 py-4 outline-none focus:border-green-600"
              >
                <option value="3000">3,000원</option>
                <option value="5000">5,000원</option>
                <option value="10000">10,000원</option>
                <option value="999999">제한 없음</option>
              </select>
            </label>

            <label className="block">
              <span className="mb-2 block text-sm font-semibold">
                도보 제한
              </span>
              <select
                value={walkLimit}
                onChange={(e) => setWalkLimit(e.target.value)}
                className="w-full rounded-xl border border-gray-200 bg-[#FAFBFA] px-4 py-4 outline-none focus:border-green-600"
              >
                <option value="5">5분 이내</option>
                <option value="10">10분 이내</option>
                <option value="15">15분 이내</option>
                <option value="30">제한 없음</option>
              </select>
            </label>

            <button
              onClick={handleSearch}
              className="self-end rounded-xl bg-[#25834C] px-8 py-4 font-semibold text-white transition hover:bg-[#19683B]"
            >
              주차장 찾기 →
            </button>
          </div>

          {message && (
            <p className="mt-4 text-sm font-medium text-[#25834C]">{message}</p>
          )}
        </div>
      </section>

      {/* Recommendation */}
      <section id="recommend" className="mx-auto max-w-7xl px-5 py-12">
        <div className="mb-6 flex flex-wrap items-end justify-between gap-3">
          <div>
            <span className="text-sm font-semibold text-[#25834C]">
              PARKING RECOMMENDATION
            </span>
            <h2 className="mt-2 text-2xl font-bold">
              {searched ? "검색 조건에 맞는 주차장" : "주차장 추천 미리보기"}
            </h2>
            <p className="mt-2 text-sm text-gray-500">
              {searched
                ? `${destination} 주변 조건에 맞는 후보입니다.`
                : "목적지를 검색하면 추천 후보가 표시됩니다."}
            </p>
          </div>

          <span className="rounded-full bg-[#E7F3E9] px-4 py-2 text-xs font-semibold text-[#267447]">
            호우 위험 우선 검토 설계
          </span>
        </div>

        <div className="grid gap-6 lg:grid-cols-[1.15fr_0.85fr]">
          {/* Parking list */}
          <div className="space-y-4">
            {filteredParking.length > 0 ? (
              filteredParking.map((parking, index) => (
                <article
                  key={parking.id}
                  className={`rounded-2xl border bg-white p-5 transition ${
                    selectedId === parking.id
                      ? "border-[#25834C] shadow-md"
                      : "border-gray-100 shadow-sm"
                  }`}
                >
                  <div className="flex items-start justify-between gap-3">
                    <div className="flex gap-4">
                      <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl bg-[#EAF4EC] text-xl font-bold text-[#25834C]">
                        {index + 1}
                      </div>

                      <div>
                        <h3 className="font-bold">{parking.name}</h3>
                        <p className="mt-1 text-sm text-gray-500">
                          {parking.description}
                        </p>
                        <div className="mt-3 flex flex-wrap gap-2 text-xs">
                          <span className="rounded-full bg-gray-100 px-3 py-1">
                            📍 {parking.distance}
                          </span>
                          <span className="rounded-full bg-gray-100 px-3 py-1">
                            🚶 도보 {parking.walking}분
                          </span>
                        </div>
                      </div>
                    </div>

                    <div className="text-right">
                      <div className="font-bold text-[#25834C]">
                        {parking.price.toLocaleString()}원
                      </div>
                      <div className="mt-1 text-xs text-gray-400">
                        요금 예시
                      </div>
                    </div>
                  </div>

                  <div className="mt-4 flex flex-wrap items-center justify-between gap-3 border-t border-gray-100 pt-4">
                    <span className="text-xs text-[#34734B]">
                      ✓ {parking.risk}
                    </span>
                    <button
                      onClick={() => {
                        setSelectedId(parking.id);
                        setShowFeedback(false);
                        setMessage("");
                      }}
                      className="rounded-lg bg-[#25834C] px-4 py-2 text-sm font-semibold text-white hover:bg-[#19683B]"
                    >
                      주차장 선택
                    </button>
                  </div>
                </article>
              ))
            ) : (
              <div className="rounded-2xl bg-white p-8 text-center text-gray-500">
                입력한 조건에 맞는 후보가 없습니다.
                <p className="mt-2 text-sm">
                  요금 또는 도보 제한을 변경해 보세요.
                </p>
              </div>
            )}

            {selectedParking && (
              <div className="rounded-2xl border border-[#BBDCC4] bg-[#F0F8F1] p-5">
                <h3 className="font-bold">
                  {selectedParking.name}을(를) 선택했어요.
                </h3>
                <p className="mt-2 text-sm text-gray-600">
                  실제 이용 가능 여부는 현장에서 확인해야 합니다.
                </p>

                {!showFeedback ? (
                  <button
                    onClick={() => setShowFeedback(true)}
                    className="mt-4 rounded-lg border border-[#25834C] px-4 py-2 text-sm font-semibold text-[#25834C]"
                  >
                    이용하지 못했어요
                  </button>
                ) : (
                  <div className="mt-4 rounded-xl bg-white p-4">
                    <p className="font-semibold">다른 주차장을 찾아볼까요?</p>
                    <p className="mt-1 text-sm text-gray-500">
                      기존 요금과 도보 조건을 유지합니다.
                    </p>
                    <button
                      onClick={handleRetry}
                      className="mt-3 rounded-lg bg-[#25834C] px-4 py-2 text-sm font-semibold text-white"
                    >
                      대체 주차장 찾기 →
                    </button>
                  </div>
                )}
              </div>
            )}
          </div>

          {/* Map placeholder */}
          <div className="relative min-h-[430px] overflow-hidden rounded-3xl border border-[#DCE6DC] bg-[#E8EFE6]">
            <div
              className="absolute inset-0 opacity-80"
              style={{
                backgroundImage:
                  "linear-gradient(35deg, transparent 46%, #FFFFFF 47%, #FFFFFF 51%, transparent 52%), linear-gradient(125deg, transparent 43%, #FFFFFF 44%, #FFFFFF 48%, transparent 49%), linear-gradient(90deg, #D4E3D2 1px, transparent 1px), linear-gradient(#D4E3D2 1px, transparent 1px)",
                backgroundSize: "100% 100%, 100% 100%, 55px 55px, 55px 55px",
              }}
            />

            <div className="absolute left-[10%] top-[15%] rounded-lg bg-white/90 px-3 py-2 text-xs text-gray-500 shadow-sm">
              화성행궁
            </div>
            <div className="absolute right-[10%] top-[35%] rounded-lg bg-white/90 px-3 py-2 text-xs text-gray-500 shadow-sm">
              팔달문
            </div>
            <div className="absolute bottom-[18%] left-[18%] rounded-lg bg-white/90 px-3 py-2 text-xs text-gray-500 shadow-sm">
              팔달구
            </div>

            {[
              { left: "25%", top: "42%" },
              { left: "56%", top: "58%" },
              { left: "75%", top: "25%" },
            ].map((pin, index) => (
              <div
                key={index}
                className="absolute"
                style={{ left: pin.left, top: pin.top }}
              >
                <div className="flex h-10 w-10 items-center justify-center rounded-full border-4 border-white bg-[#25834C] font-bold text-white shadow-lg">
                  {index + 1}
                </div>
              </div>
            ))}

            <div className="absolute bottom-4 left-4 right-4 rounded-xl bg-white/95 p-4 shadow-sm backdrop-blur">
              <div className="flex items-center justify-between">
                <div>
                  <p className="font-bold">주차장 위치 지도</p>
                  <p className="mt-1 text-xs text-gray-500">
                    실제 지도는 카카오맵 API 연동 후 표시됩니다.
                  </p>
                </div>
                <span className="text-2xl">📍</span>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Guide */}
      <section id="guide" className="bg-white py-12">
        <div className="mx-auto max-w-7xl px-5">
          <div className="text-center">
            <span className="text-sm font-semibold text-[#25834C]">
              HOW IT WORKS
            </span>
            <h2 className="mt-2 text-2xl font-bold">
              파릇파릇은 이렇게 작동합니다.
            </h2>
          </div>

          <div className="mt-8 grid gap-4 md:grid-cols-3">
            {[
              {
                number: "01",
                title: "목적지와 조건 입력",
                description: "목적지, 요금, 도보 제한을 설정합니다.",
              },
              {
                number: "02",
                title: "위험 후보 우선 제외",
                description: "호우 시 침수위험을 고려해 후보를 검토합니다.",
              },
              {
                number: "03",
                title: "대체 주차장 재추천",
                description: "이용하지 못했다면 기존 조건으로 다시 탐색합니다.",
              },
            ].map((item) => (
              <div key={item.number} className="rounded-2xl bg-[#F7F9F6] p-6">
                <span className="text-sm font-bold text-[#25834C]">
                  {item.number}
                </span>
                <h3 className="mt-3 font-bold">{item.title}</h3>
                <p className="mt-2 text-sm leading-6 text-gray-500">
                  {item.description}
                </p>
              </div>
            ))}
          </div>

          <p className="mt-8 text-center text-xs leading-5 text-gray-400">
            침수위험 정보는 예측·공간자료에 기반한 참고 정보이며, 개별 주차장의
            안전이나 침수 발생 여부를 보장하지 않습니다.
          </p>
        </div>
      </section>

      <footer className="bg-[#24352B] px-5 py-8 text-center text-sm text-white/70">
        <p className="font-bold text-white">파릇파릇</p>
        <p className="mt-2">기후 적응형 주차 안내 솔루션</p>
        <p className="mt-4 text-xs">© 2026 Team 파릇파릇</p>
      </footer>
    </main>
  );
}
