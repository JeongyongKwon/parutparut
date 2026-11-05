"""임시 규칙·가중치. ⚠️ TEMP: 홍수 연구원 인터뷰와 BE 분 확정 후 교체한다."""

# ── 추천 점수 가중치 (합이 1일 필요는 없지만 1로 맞춰 둠) ──
W_FEE = 0.4     # TEMP
W_DRIVE = 0.3   # TEMP
W_WALK = 0.3    # TEMP

# ── 경로 추정(실제 경로 호출을 안 쓸 때/실패했을 때) ──
WALK_DETOUR = 1.3        # 도보거리 = 직선거리 × 1.3   (TEMP)
DRIVE_DETOUR = 1.4       # 운전거리 = 직선거리 × 1.4   (TEMP)
DRIVE_SPEED_KMH = 25.0   # 도심 평균 속도              (TEMP)
DRIVE_BASE_MIN = 2.0     # 출발·주차 진입 기본 시간(분) (TEMP)

# ── 점수 기준값: 사용자가 상한을 정하지 않았을 때 쓰는 기준 (이 값에 가까울수록 감점이 큼) ──
REF_FEE = 5000.0    # 시간당 요금(원)   (TEMP)
REF_DRIVE = 30.0    # 운전시간(분)      (TEMP)
REF_WALK = 1000.0   # 도보거리(m)       (TEMP)
