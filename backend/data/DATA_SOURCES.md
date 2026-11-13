> 현재 데모 DB 80곳의 적용 현황은 [FINAL_DB_REVIEW.md](FINAL_DB_REVIEW.md)를 참고하세요. 아래는 기존 조사 기록입니다.

# 최신 자료 안내

capacity 및 시설 유형의 최신 근거는 [FACILITY_REVIEW.md](FACILITY_REVIEW.md)를 참조하세요. capacity 24곳 공개자료 반영, 미확인10곳 NULL. roof_type과 숫자형 침수심은 삭제되었습니다. 현재 generate_demo.py는 현재 CSV를 사용합니다.

## 아래는 최초 데모 생성 당시의 기록 (현재 계약 아님)

> 2026-11-13 최신 안내: 현재 34곳(팔달구21+권선구13)입니다. 아래 내용은 과거 조사 기록이며 현재 상태와 다릅니다. 신규 좌표 출처와 지도 판정 결과는 [FLOOD_MATCH_REPORT.md](FLOOD_MATCH_REPORT.md), 상세 근거는 v2_field_evidence.json을 확인하세요. 현재 입력 원본은 demo_parking.csv이고 generate_demo.py는 예제 JSON만 갱신합니다. reviewed_places.json으로 CSV를 되돌리지 마세요.

> 2026-11-06 갱신 안내: 아래는 이전 조사/연동 기록을 포함합니다. 현재 기준은 backend/README.md와 TEAM_HANDOFF.md입니다. demo_parking.csv는 연무대를 제외한 21곳이며 실제 ID가 반영됐습니다. reviewed_places.json은 생성 원본이 아닙니다. 구형 sample.db와 임시 추천 분기는 팀원 정리 대상입니다.

# 실제 장소 기반 데모: 확인 범위

이 파일의 대상은 사용자 지정 22곳이다. 이름·주소·첫 60분 요금은 사용자 제공값을 그대로 사용했다. 추가 1시간 요금은 추천점수에 쓰지 않는다. fee_per_hour의 의미는 첫 60분 예상요금이다. 실제 운용 자료가 아니라 API 연결 준비용 데모다.

## 아직 완료되지 않은 부분

- 실제 카카오 장소 ID: 22곳 모두 미확인. 카카오 장소 페이지는 웹 도구에서 robots 접근 차단됨. 공개 검색에서도 해당 주차장의 ID를 확정할 근거를 얻지 못했다. 다른 서비스의 숫자 ID나 시설 본체 ID를 카카오 주차장 ID로 복사하지 않았다.
- 실제 카카오 ID를 얻기 전까지 DB kakao_ids에는 `demo-kakao-001` 형식의 모의 연결 ID를 넣었다. 이는 실제 PK6 응답과 연결되지 않는다. 첫 행의 `demo-kakao-001-alias`도 중복 추천 테스트용이다.
- 주차장 좌표는 11곳만 아래 공개 자료에서 확보했다. 나머지 11곳은 latitude/longitude 모두 NULL이다. 근처 건물이나 주소의 추정 좌표로 채우지 않았다.
- 기상청 격자는 사용자 제공 13곳을 그대로 입력했다. 독립 검증/좌표 변환은 하지 않았다. 나머지 9곳은 nx/ny 모두 NULL이며 기존 정책에 따라 기상 누락 안내가 나온다.
- 실제 좌표가 없는 행은 외부 실제 경로 조회에 사용할 수 없다. 그 행의 모의 경로 입력으로 점수 함수를 테스트하는 것은 가능하다.

## 좌표 출처

공개 2차 자료의 좌표이며 카카오 PK6 좌표와 대조하지 않았다. 입구 좌표라는 보장은 없다. 요금은 아래 사이트의 요금으로 덮어쓰지 않았다.

| parking_id | 이름 | 위도 | 경도 | 출처 |
|---|---|---|---|---|
| 3 | 장안동 공영 | 37.28652318 | 127.01441216 | https://parking.govpped.com/parking/202-2-000011 |
| 4 | 남수동 | 37.280933 | 127.019451 | https://parking.loveash.kr/parking/206 |
| 5 | 선경도서관 | 37.283862 | 127.010432 | https://parking.loveash.kr/parking/199 |
| 6 | 교동공영 | 37.27321263 | 127.01535140 | https://parking.govpped.com/parking/202-2-000001 |
| 7 | 창룡공영 | 37.291344 | 127.027996 | https://parking.loveash.kr/parking/202 |
| 8 | 우만공원 | 37.28713732 | 127.03213528 | https://megojigo.com/evcharging/125907 (해당 주차장 내 충전소 좌표) |
| 9 | 우만2동 | 37.27696748 | 127.0434657 | https://roadtriplab.com/evcharging/125922 (해당 주차장 내 충전소 좌표) |
| 10 | 화서시장 | 37.27905120 | 127.00233255 | https://parking.govpped.com/parking/202-2-000013 |
| 11 | 꽃뫼환승 | 37.28508836 | 126.98628250 | https://parking.govpped.com/parking/202-2-000002 |
| 12 | 인계동주택 | 37.27178632 | 127.02384200 | https://parking.govpped.com/parking/202-2-000007 |
| 13 | 인계공영 | 37.27438661 | 127.03058730 | https://parking.govpped.com/parking/202-2-000006 |

수원시립미술관 시설 본체의 좌표는 공개 자료에 있지만 주차장 입구와 동일하다는 근거가 없어 주차장 좌표로 넣지 않았다. 민영 주차장의 다른 서비스 ID도 카카오 ID가 아니다.

## 수정 흐름

`reviewed_places.json`이 22곳의 장소 원본이다. `verified_kakao_ids`에 확인된 실제 카카오 ID를 문자열 목록으로 입력하고, 좌표/격자와 coordinate_source/grid_source도 갱신한다. 다음 명령을 실행하면 CSV, 예제 및 DB가 반영된다.

```powershell
py -3 generate_demo.py
py -3 cli.py seed-demo
```

데모 실행을 위해 모의 ID는 함께 유지한다. 추천 시 카카오 ID를 정수로 바꾸지 않는다. CSV만 직접 편집해 import-csv로 반영할 수도 있지만 이후 generate_demo를 실행하면 원본 JSON 기준으로 다시 작성되므로 원본도 함께 갱신한다.

capacity와 다섯 침수심은 고정 모의값이다. roof_type은 모두 unknown이다. 이 값들로 실제 시설 안전성을 주장하지 않는다.
