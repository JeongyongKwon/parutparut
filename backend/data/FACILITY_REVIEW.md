# 시설 유형·하천 인접 수동 검토 (2026-11-13)

시설 유형 5곳, 하천 인접 여부 6곳을 확인했습니다. 지도 검토는 대표점 기준의 수동 판단이며 수리학적 안전 판정이나 현장 실측이 아닙니다. 별도 거리 임계값을 만들지 않았습니다. 미확인 near_river는 NULL로 두고 기존 임의값을 제거했습니다. 현재 정책상 NULL 후보는 near_river_unavailable로 제외됩니다.

하천 지도에 포함되는 것과 하천변에 직접 인접하는 것은 다른 조건입니다. 시설 유형 unknown은 추천 제외 조건이 아닙니다. roof_type은 지상/지하 위치 구분을 위한 호환 필드로 유지합니다.

| ID | 이름 | 하천 인접 | 시설 유형 | 확인 출처 |
|---|---|---|---|---|
| 1 | [DEMO] 화성행궁 주차장 | 0 | unknown | [near_river](https://www.openstreetmap.org/?mlat=37.284675995598796&mlon=127.01555051537927#map=17/37.284675995598796/127.01555051537927) |
| 3 | [DEMO] JangAnDong Public Parking lot | 0 | unknown | [near_river](https://www.openstreetmap.org/?mlat=37.28652318&mlon=127.01441216#map=17/37.28652318/127.01441216) |
| 4 | [DEMO] 남수동 공영주차장 | 0 | unknown | [near_river](https://www.openstreetmap.org/?mlat=37.280933&mlon=127.019451#map=17/37.280933/127.019451) |
| 5 | [DEMO] 선경도서관 주차장 | 0 | unknown | [near_river](https://www.openstreetmap.org/?mlat=37.283862&mlon=127.010432#map=17/37.283862/127.010432) |
| 6 | [DEMO] 교동공영주차장 | 0 | unknown | [near_river](https://www.openstreetmap.org/?mlat=37.27321263&mlon=127.0153514#map=17/37.27321263/127.0153514) |
| 7 | [DEMO] 창룡공영주차장 | 미확인(NULL) | unknown | 추가 확인 필요 |
| 8 | [DEMO] 우만공원공영주차장 | 미확인(NULL) | unknown | 추가 확인 필요 |
| 9 | [DEMO] 우만2동공영주차장 | 미확인(NULL) | unknown | 추가 확인 필요 |
| 10 | [DEMO] 화서시장공영주차장 | 미확인(NULL) | parking_building | [facility_type](https://www.welfarehello.com/community/hometownNews/수원-화서시장에-공영주차장이-생겼어요--099df1d5-6ec8-4ac9-be69-4dbba93ea08b) |
| 11 | [DEMO] 꽃뫼환승 공영주차장 | 미확인(NULL) | unknown | 추가 확인 필요 |
| 12 | [DEMO] 인계동주택 공영주차장 | 미확인(NULL) | unknown | 추가 확인 필요 |
| 13 | [DEMO] 인계 공영주차장 | 미확인(NULL) | unknown | 추가 확인 필요 |
| 14 | [DEMO] 한우물주차장 | 미확인(NULL) | unknown | 추가 확인 필요 |
| 15 | [DEMO] 가온주차장 | 미확인(NULL) | unknown | 추가 확인 필요 |
| 16 | [DEMO] 운호 민영주차장 | 미확인(NULL) | unknown | 추가 확인 필요 |
| 17 | [DEMO] 중앙리즈몰 주차장 | 미확인(NULL) | unknown | 추가 확인 필요 |
| 18 | [DEMO] 해피니스 주차장 | 미확인(NULL) | unknown | 추가 확인 필요 |
| 19 | [DEMO] 팔창주차장 | 미확인(NULL) | unknown | 추가 확인 필요 |
| 20 | [DEMO] 동선유료주차장 | 미확인(NULL) | unknown | 추가 확인 필요 |
| 21 | [DEMO] 제일주차장 | 미확인(NULL) | unknown | 추가 확인 필요 |
| 22 | [DEMO] 수원시립미술관 주차장 | 미확인(NULL) | underground | [facility_type](https://suma.suwon.go.kr/news/qna_list.do) |
| 23 | [DEMO] 터미널공영 | 미확인(NULL) | unknown | 추가 확인 필요 |
| 24 | [DEMO] 수원화물공영차고지(고색) | 미확인(NULL) | unknown | 추가 확인 필요 |
| 25 | [DEMO] 곡반정동제7공영 | 미확인(NULL) | unknown | 추가 확인 필요 |
| 26 | [DEMO] 곡반정동제8공영 | 미확인(NULL) | unknown | 추가 확인 필요 |
| 27 | [DEMO] 곡반2공영 | 미확인(NULL) | unknown | 추가 확인 필요 |
| 28 | [DEMO] 구운공원공영 | 미확인(NULL) | mixed | [facility_type](https://news.suwon.go.kr/_Ext/news/viewPrint.php?reqIdx=202601141429165746) |
| 29 | [DEMO] 역세권1지구 | 1 | unknown | [near_river](https://www.openstreetmap.org/?mlat=37.261139424&mlon=126.9904924111#map=17/37.261139424/126.9904924111) |
| 30 | [DEMO] 농수산시장 | 미확인(NULL) | unknown | 추가 확인 필요 |
| 31 | [DEMO] 권선지하공영 | 미확인(NULL) | underground | [facility_type](https://parking.suwonudc.co.kr/parking/parkingMap) |
| 32 | [DEMO] 수원역환승 | 미확인(NULL) | building_attached | [facility_type](https://ews21.tistory.com/36887?category=629640) |
| 33 | [DEMO] 세류역환승 | 미확인(NULL) | unknown | 추가 확인 필요 |
| 34 | [DEMO] 대황교화물 | 미확인(NULL) | unknown | 추가 확인 필요 |
| 35 | [DEMO] 권선구청 부설 | 미확인(NULL) | unknown | 추가 확인 필요 |

## 해석 및 후속 확인

- 29번은 서호천 동측 수변 녹지에 붙은 주차장 부지로 보아 인접으로 판정했습니다. 1·3·4·5·6번은 대표점과 수원천 사이에 시가지 블록이 있어 직접 하천변이 아닌 것으로 판정했습니다.
- 1번의 저장 대표점은 공개 지도에서 화성행궁 주차장 명칭 위치와 재대조가 필요합니다. 이번 작업에서는 기존 좌표와 카카오 ID를 변경하지 않았습니다. 팀원의 ID 확인 시 함께 검토하세요. 대표점이 바뀌면 지도 포함 판정도 재실행해야 합니다.
- 10번은 수원시 시민서포터즈 재게시의 지상 주차건물 설명, 22번은 미술관 공식 지하주차장 안내, 28번은 수원시 인터넷신문의 지상/지하 주차면 설명, 31번은 운영기관의 지하 공영주차장 명칭, 32번은 환승센터 방문기의 지상1층 주차 설명을 근거로 분류했습니다.
- 시설 정보 출처의 게시 시점과 현황이 다를 수 있습니다. 건물에 지하층이 있다는 이유만으로 주차장을 지하로 지정하지 않았습니다.
- 카카오 ID·요금은 팀원 담당입니다. 고색·대황교 화물차고지의 일반 승용차 이용 가능성은 추가 확인이 필요합니다.
