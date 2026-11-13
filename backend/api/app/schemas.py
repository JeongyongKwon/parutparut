"""API 요청·응답 모델 (프론트·BE와 맞출 계약).

DB 스키마가 확정되기 전이므로 FloodRecord 는 모든 필드를 선택값으로 둔다.
"""
from typing import Any, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator


# ───────────── 공통 ─────────────
class LatLng(BaseModel):
    lat: float = Field(ge=-90, le=90, description="위도 (WGS84)")
    lng: float = Field(ge=-180, le=180, description="경도 (WGS84)")


# ───────────── 요청 ─────────────
class Preferences(BaseModel):
    """사용자가 초기 설정하는 상한 조건. None 이면 '제한 없음'."""

    max_fee_per_hour: int | None = Field(None, ge=0, description="시간당 요금 상한(원)")
    max_drive_min: int | None = Field(None, ge=1, description="현재 위치→주차장 운전시간 상한(분)")
    max_walk_m: int | None = Field(None, ge=50, description="주차장→목적지 도보거리 상한(m)")


class RecommendRequest(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "origin": {"lat": 37.2660, "lng": 127.0007},
                    "destination": {"lat": 37.2819, "lng": 127.0143},
                    "preferences": {
                        "max_fee_per_hour": 5000,
                        "max_drive_min": 20,
                        "max_walk_m": 800,
                    },
                }
            ]
        }
    )

    origin: LatLng = Field(description="현재 위치")
    destination: LatLng | None = Field(None, description="목적지 좌표 (프론트가 좌표를 보낼 때)")
    destination_query: str | None = Field(None, description="목적지 텍스트 (좌표가 없을 때만 사용)")
    preferences: Preferences = Field(default_factory=Preferences)
    simulate_rain: bool = Field(False, description="시연·테스트용: 호우 상황을 강제로 켠다")

    @model_validator(mode="after")
    def check_destination(self) -> Self:
        if self.destination is None and not (self.destination_query or "").strip():
            raise ValueError("destination 또는 destination_query 중 하나는 필요합니다.")
        return self


# ───────────── 응답 ─────────────
class SearchedItem(BaseModel):
    """카카오 탐색으로 찾은 주차장 (DB 등록 여부와 무관)."""

    kakao_id: str
    parking_id: int | None = Field(None, description="DB에 없으면 null")
    name: str
    lat: float
    lng: float
    distance_m: int | None = Field(None, description="목적지로부터 직선거리(m)")
    in_db: bool


class ParkingRef(BaseModel):
    parking_id: int
    name: str


class ScoredParking(ParkingRef):
    score: float = Field(description="추천 점수 (높을수록 좋음)")
    # 아래는 DB가 아니라 이번 요청에서 계산한 값이라 추천 응답에 함께 담는다.
    fee_per_hour: int | None = None
    drive_min: float | None = Field(None, description="현재 위치→주차장 운전시간(분)")
    walk_m: int | None = Field(None, description="주차장→목적지 도보거리(m)")
    risk_level: str | None = Field(None, description="low|mid|high|unknown")
    route_source: Literal["kakao", "estimate"] | None = Field(
        None, description="경로 값 출처. estimate 는 직선거리 기반 추정값"
    )


class Top3Item(ScoredParking):
    rank: int = Field(ge=1, le=3)


class ExcludedItem(BaseModel):
    kakao_id: str | None = None
    parking_id: int | None = None
    name: str
    stage: Literal["not_in_db", "prefilter", "risk", "limit", "policy", "route", "data_missing", "other"] = Field(
        description="어느 단계에서 제외됐는지"
    )
    reason: str = Field(description="사용자에게 보여줄 제외 사유")
    reason_code: str | None = None
    reason_codes: list[str] = Field(default_factory=list)
    lat: float | None = Field(None, description="지도에 회색 마커로 표시할 때 쓰는 카카오 검색 좌표")
    lng: float | None = None
    risk: dict[str, Any] | None = None


class Meta(BaseModel):
    radius_used_m: int = Field(description="최종 탐색 반경(m)")
    degraded: bool = Field(False, description="외부 API 실패 등으로 대체값을 쓴 경우 true")
    warnings: list[str] = Field(default_factory=list)
    reason: str | None = Field(None, description="후보가 부족할 때의 이유 등")
    warning_level: Literal["none", "advisory", "warning", "unknown"] | None = Field(
        None, description="수원 호우특보 상태. none=없음, advisory=주의보, warning=경보, unknown=조회 실패"
    )
    assumptions: list[str] = Field(
        default_factory=list, description="전문가 확정 전 임시 규칙·가정 안내 (화면 하단 고지용)"
    )


class Recommendation(BaseModel):
    """BE 평가·점수 함수가 돌려준 추천 1건. recommendations 배열 순서가 추천 순위다."""

    rank: int = Field(ge=1)
    parking_id: int
    kakao_id: str
    kakao_ids: list[str] = Field(default_factory=list)
    name: str
    lat: float | None = Field(None, description="카카오 검색 좌표 (지도 표시용)")
    lng: float | None = None
    fee_per_hour: int | None = None
    driving_time_min: float | None = None
    walking_distance_m: float | None = None
    score: float = Field(description="BE 점수 (높을수록 좋음)")
    risk: dict[str, Any] = Field(default_factory=dict, description="BE 위험평가 상세")
    warning: str | None = None
    route_source: str | None = None
    driving_source: str | None = None
    walking_source: str | None = None


class RecommendResponse(BaseModel):
    schema_version: str = Field("2.0", description="응답 형식 버전")
    searched: list[SearchedItem]
    filtered: list[ParkingRef] = Field(default_factory=list)
    scored: list[ScoredParking] = Field(default_factory=list)
    top3: list[Top3Item] = Field(default_factory=list)
    excluded: list[ExcludedItem]
    meta: Meta
    # ── BE 함수 연결 시 채워지는 필드 (BACKEND_PATH 설정 시) ──
    status: str | None = Field(None, description="ok | insufficient")
    recommendations: list[Recommendation] = Field(default_factory=list, description="최대 5개")
    count: int | None = None
    requested_count: int | None = None
    shortfall: int | None = None
    needs_more_candidates: bool = False
    termination_reason: str | None = None
    excluded_counts: dict[str, int] = Field(default_factory=dict)
    shortfall_reasons: list[str] = Field(default_factory=list)


# ───────────── DB 모델 (BE 컬럼 기준, 스키마 확정 전) ─────────────
class FloodRecord(BaseModel):
    """침수정보 1건. 형식이 확정되지 않아 전부 선택값."""

    kind: str | None = Field(None, description="침수자료 종류 (침수흔적도/도시침수지도 등)")
    return_period_years: int | None = Field(None, description="시나리오 재현빈도(년)")
    duration_min: int | None = Field(None, description="강우 지속시간(분)")
    event_year: int | None = Field(None, description="발생연도")
    depth_m: float | None = Field(None, description="침수심(m)")
    risk_grade: str | None = Field(None, description="위험등급")


class Parking(BaseModel):
    near_river: int | None = None
    facility_type: Literal["underground", "parking_building", "outdoor_open", "outdoor_covered", "unknown"] = "unknown"
    urban_flood_30y: int | None = None
    urban_flood_50y: int | None = None
    urban_flood_80y: int | None = None
    urban_flood_100y: int | None = None
    urban_flood_500y: int | None = None
    local_river_flood_50y: int | None = None
    local_river_flood_80y: int | None = None
    local_river_flood_100y: int | None = None
    local_river_flood_200y: int | None = None
    local_river_flood_500y: int | None = None
    national_river_flood_100y: int | None = None
    national_river_flood_200y: int | None = None
    national_river_flood_500y: int | None = None

    parking_id: int
    kakao_ids: list[str] = Field(default_factory=list)
    kakao_id: str | None = None  # 카카오에서 못 찾은 주차장은 비어 있을 수 있다
    name: str
    address: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    fee_per_hour: int | None = None
    capacity: int | None = None
    kma_nx: int | None = None
    kma_ny: int | None = None


class ParkingDetail(Parking):
    """기본정보와 빈도별 지도 포함값. 폐기한 데모 수심은 반환하지 않는다."""
