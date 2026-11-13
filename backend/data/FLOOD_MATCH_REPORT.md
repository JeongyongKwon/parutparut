> 현재 데모 DB 80곳의 적용 현황은 [FINAL_DB_REVIEW.md](FINAL_DB_REVIEW.md)를 참고하세요. 아래는 기존 조사 기록입니다.

# 대표 좌표 및 침수지도 반영 결과 (2026-11-13)

34곳 × 13개 지도 포함 필드 = 442개. NULL 없음. 도형 밖은 사용자 승인 분석 범위 가정으로 0, 경계는 1입니다.
팔달구 국가하천 63개 값은 사용자 지정 비침수 가정이며 지도 분석 결과와 구분합니다.

## 새로 확보한 권선구 대표 좌표

공개 재게시 자료의 이름·주소를 대조했습니다. 24번은 동일 주소 건물·대지의 대표점입니다. 출입구 좌표나 현장 측량값은 아닙니다.

| ID | 이름 | 경도 | 위도 | 기상청 격자 | 출처 |
|---|---|---|---|---|---|
| 23 | [DEMO] 터미널공영 | 127.0207006 | 37.25018811 | (61, 120) | [자료](https://parking.govpped.com/parking/201-2-000007) |
| 24 | [DEMO] 수원화물공영차고지(고색) | 126.988584670777 | 37.2381349151076 | (60, 120) | [자료](https://zippoom.com/부동산/경기-수원시-권선구-고색동-551/5xtq1i) |
| 25 | [DEMO] 곡반정동제7공영 | 127.0351468107 | 37.2444036623 | (61, 120) | [자료](https://life.ttpk.co.kr/parking/15124) |
| 26 | [DEMO] 곡반정동제8공영 | 127.0335579688 | 37.2413083522 | (61, 120) | [자료](https://life.ttpk.co.kr/parking/15125) |
| 27 | [DEMO] 곡반2공영 | 127.0306259 | 37.23952389 | (61, 120) | [자료](https://life.ttpk.co.kr/parking/15155) |
| 28 | [DEMO] 구운공원공영 | 126.9758424 | 37.2787033 | (60, 120) | [자료](https://life.ttpk.co.kr/parking/15126) |
| 29 | [DEMO] 역세권1지구 | 126.9904924111 | 37.261139424 | (60, 120) | [자료](https://life.ttpk.co.kr/parking/15123) |
| 30 | [DEMO] 농수산시장 | 127.0304237 | 37.25489793 | (61, 120) | [자료](https://life.ttpk.co.kr/parking/15128) |
| 31 | [DEMO] 권선지하공영 | 127.0188254 | 37.25910245 | (61, 120) | [자료](https://parking.govpped.com/parking/201-2-000002) |
| 32 | [DEMO] 수원역환승 | 126.998785 | 37.26568452 | (60, 120) | [자료](https://life.ttpk.co.kr/parking/15121) |
| 33 | [DEMO] 세류역환승 | 127.0145079 | 37.24341416 | (61, 120) | [자료](https://life.ttpk.co.kr/parking/15120) |
| 34 | [DEMO] 대황교화물 | 127.0218832 | 37.23051924 | (61, 119) | [자료](https://life.ttpk.co.kr/parking/15119) |
| 35 | [DEMO] 권선구청 부설 | 126.9718985 | 37.25763416 | (60, 120) | [자료](https://life.ttpk.co.kr/parking/15127) |

## 침수 도형에 포함된 대표점

| ID | 이름 | 포함된 지도 필드 |
|---|---|---|
| 10 | [DEMO] 화서시장공영주차장 | urban_flood_50y, urban_flood_80y, urban_flood_100y, urban_flood_500y |
| 11 | [DEMO] 꽃뫼환승 공영주차장 | urban_flood_30y, urban_flood_50y, urban_flood_80y, urban_flood_100y, urban_flood_500y |
| 24 | [DEMO] 수원화물공영차고지(고색) | local_river_flood_50y, local_river_flood_80y, local_river_flood_100y, local_river_flood_200y, local_river_flood_500y |
| 25 | [DEMO] 곡반정동제7공영 | local_river_flood_80y, local_river_flood_100y, local_river_flood_200y, local_river_flood_500y |
| 26 | [DEMO] 곡반정동제8공영 | local_river_flood_50y, local_river_flood_80y, local_river_flood_100y, local_river_flood_200y, local_river_flood_500y |
| 29 | [DEMO] 역세권1지구 | local_river_flood_50y, local_river_flood_80y, local_river_flood_100y, local_river_flood_200y, local_river_flood_500y |
| 32 | [DEMO] 수원역환승 | urban_flood_500y |
| 34 | [DEMO] 대황교화물 | local_river_flood_100y, local_river_flood_200y, local_river_flood_500y |

나머지 지도 포함값은 0입니다. 시설 전체의 안전성을 보장하는 판정은 아닙니다.

## 수심 및 남은 자료

- 원본 SEG_CODE와 잠정 수심 구간은 v2_field_evidence.json에 보존합니다. N330~N334의 공식 코드표 확인은 남아 있습니다.
- 0.5m 이하 구간을 0.25m 등 단일 수심으로 변환하지 않았습니다. 기존 flood_depth_*_m 5컬럼은 제거했습니다.
- 권선구 kakao_ids와 첫60분 요금은 팀원 입력 대상입니다. 시설 유형·하천 인접 여부의 최신 확인 상태는 FACILITY_REVIEW.md를 보세요.
- 원본 지도·DB 백업은 Git 제외이며 DB_real은 변경하지 않았습니다.

## 실행 검증

오프라인 테스트 29개 통과. DB 무결성 정상, 두 CSV와 DB 일치, 임시 DB에 CSV 2회 입력해 중복 없음 확인. 원본 백업과 비교해 좌표·격자·지도 필드 외 기존 값 보존 확인. 실제 API 호출과 현장 측량 검증은 하지 않았습니다.
