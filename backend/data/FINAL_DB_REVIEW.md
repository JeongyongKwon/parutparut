# DB_demo 후보 대조표

총 132곳. 팔달구 42, 권선구 23, 영통구 41, 장안구 26. 행정동 범위 36곳, 주차장 수 상한 없음.
영통1동·영통3동·망포1동은 행정동 경계로 제외했다. 영통구 9개 동을 기준으로 광교2동을 포함했다. `near_river`는 2026-11-16 사용자 판정을 반영해 15곳에 `1`, 117곳에 `0`을 입력했다. 정자1동은 범위에 포함되지만 반영된 주차장이 없다.

| 구 | 대상 행정동 |
|---|---|
| 장안구 | 송죽동, 영화동, 율천동, 정자1동, 정자2동, 정자3동, 조원1동, 조원2동 |
| 팔달구 | 고등동, 매교동, 매산동, 우만1동, 우만2동, 인계동, 지동, 행궁동, 화서1동, 화서2동 |
| 권선구 | 곡선동, 구운동, 권선1동, 권선2동, 서둔동, 세류1동, 세류2동, 세류3동, 평동 |
| 영통구 | 광교1동, 광교2동, 망포2동, 매탄1동, 매탄2동, 매탄3동, 매탄4동, 영통2동, 원천동 |

## 반영 주차장

현재 ID는 기존 DB의 순서에 따라 1~132로 다시 부여했다. `이전 ID` 열에서 기존 번호를 확인할 수 있다.

| ID | 주차장 | 행정동 | 주소 | 카카오 | 원/시간 | 요금 근거 | 이용 조건 | 이전 ID |
|---:|---|---|---|---|---:|---|---|---:|
| 1 | 화성행궁 주차장 | 행궁동 | 경기도 수원시 팔달구 행궁로 18 | [1530033100](https://place.map.kakao.com/1530033100) | 2,400 | [공개 요율](https://www.suwon.go.kr/web/board/BD_board.view.do?bbsCd=1042&seq=20250114110750989) · B30=900 | — | 1 |
| 2 | 연무대주차장 | 행궁동 | 경기도 수원시 팔달구 매향동 3-17 | [17122359](https://place.map.kakao.com/17122359) | 2,400 | [공개 요율](https://www.suwon.go.kr/web/board/BD_board.view.do?bbsCd=1042&seq=20250114110750989) | 관광시설, 최초 30분 900원 | 2 |
| 3 | 장안동공영주차장 | 행궁동 | 경기도 수원시 팔달구 정조로885번길 1 | [1445166892](https://place.map.kakao.com/1445166892) | 3,000 | [공개 요율](https://car.kbizin.com/parking/gyeonggi/suwonsi/jangandonggongyeong) · F60 | — | 3 |
| 4 | 남수동 공영주차장 | 행궁동 | 경기도 수원시 팔달구 창룡대로26번길 19 | [24923464](https://place.map.kakao.com/24923464) | 1,800 | [공개 요율](https://www.suwon.go.kr/sw-www/sw-visitsuwon/sw-visitsuwon-01/sw-visitsuwon-01-01/sw-visitsuwon-01-01-01.jsp) · F60 | — | 4 |
| 5 | 선경도서관 주차장 | 행궁동 | 경기도 수원시 팔달구 신풍로23번길 68 | [834448147](https://place.map.kakao.com/834448147), [18579189](https://place.map.kakao.com/18579189) | 1,800 | [공개 요율](https://place.map.kakao.com/834448147) · F60 | — | 5 |
| 6 | 교동공영주차장 | 매교동 | 경기도 수원시 팔달구 향교로 140 | [147575939](https://place.map.kakao.com/147575939) | 1,800 | [공개 요율](https://parking.suwonudc.co.kr/parking/parkingMap) · F60 | — | 6 |
| 7 | 창룡공영주차장 | 우만1동 | 경기도 수원시 팔달구 월드컵로381번길 2 | [26427718](https://place.map.kakao.com/26427718) | 1,800 | [공개 요율](https://parking.suwonudc.co.kr/parking/parkingMap) · F60 | — | 7 |
| 8 | 우만공원공영주차장 | 우만1동 | 경기도 수원시 팔달구 세지로 436 | [14974026](https://place.map.kakao.com/14974026) | 1,800 | [공개 요율](https://parking.suwonudc.co.kr/parking/parkingMap) · F60 | — | 8 |
| 9 | 우만2동공영주차장 | 우만2동 | 경기도 수원시 팔달구 아주로27번길 5 | [863263866](https://place.map.kakao.com/863263866) | 1,800 | [공개 요율](https://parking.suwonudc.co.kr/parking/parkingMap) · F60 | — | 9 |
| 10 | 화서시장공영주차장 | 화서1동 | 경기도 수원시 팔달구 팔달로119번길 29 | [1418817977](https://place.map.kakao.com/1418817977) | 3,000 | [공개 요율](https://car.kbizin.com/parking/gyeonggi/suwonsi/hwaseosijanggongyeongjuchajang) · F60 | — | 10 |
| 11 | 꽃뫼환승 공영주차장 | 화서2동 | 경기도 수원시 팔달구 화산로6번길 6 | [11495117](https://place.map.kakao.com/11495117) | 1,800 | [공개 요율](https://parking.suwonudc.co.kr/parking/parkingMap) · F60 | — | 11 |
| 12 | 인계동주택 공영주차장 | 인계동 | 경기도 수원시 팔달구 세지로 233 | [20563003](https://place.map.kakao.com/20563003) | 1,200 | [공개 요율](https://parking.suwonudc.co.kr/parking/parkingMap) · F60 | — | 12 |
| 13 | 인계 공영주차장 | 인계동 | 경기도 수원시 팔달구 장다리로306번길 24 | [11505264](https://place.map.kakao.com/11505264) | 1,800 | [공개 요율](https://parking.suwonudc.co.kr/parking/parkingMap) · F60 | — | 13 |
| 14 | 한우물주차장 | 행궁동 | 경기도 수원시 팔달구 정조로801번길 32 | [20593324](https://place.map.kakao.com/20593324) | 3,000 | [공개 요율](https://place.map.kakao.com/20593324) | — | 14 |
| 15 | 가온주차장 | 행궁동 | 경기도 수원시 팔달구 창룡대로8번길 28 | [768258493](https://place.map.kakao.com/768258493) | 3,000 | [공개 요율](https://place.map.kakao.com/768258493) | — | 15 |
| 16 | 운호 민영주차장 | 행궁동 | 경기도 수원시 팔달구 정조로796번길 12 | [1559369737](https://place.map.kakao.com/1559369737) | 3,000 | [공개 요율](https://place.map.kakao.com/1559369737) | — | 16 |
| 17 | 중앙리즈몰 주차장 | 행궁동 | 경기도 수원시 팔달구 정조로 781 | [1194784629](https://place.map.kakao.com/1194784629) | 2,000 | [공개 요율](https://place.map.kakao.com/1194784629) | — | 17 |
| 18 | 해피니스 주차장 | 행궁동 | 경기도 수원시 팔달구 정조로 735 | [20588718](https://place.map.kakao.com/20588718) | 2,000 | [공개 요율](https://place.map.kakao.com/20588718) | — | 18 |
| 19 | 동선유료주차장 | 행궁동 | 경기도 수원시 팔달구 정조로788번길 10 | [1180509001](https://place.map.kakao.com/1180509001) | 3,000 | [공개 요율](https://place.map.kakao.com/1180509001) · B60=3000 | — | 20 |
| 20 | 제일주차장 | 행궁동 | 경기도 수원시 팔달구 팔달로2가 70-1 | [16319841](https://place.map.kakao.com/16319841) | 4,200 | [공개 요율](https://place.map.kakao.com/16319841) · B60=4100 | — | 21 |
| 21 | 수원시립미술관 주차장 | 행궁동 | 경기도 수원시 팔달구 정조로 833 | [1310605407](https://place.map.kakao.com/1310605407) | 9,000 | [공개 요율](https://place.map.kakao.com/1310605407) · B30=1000 | — | 22 |
| 22 | 터미널 공영주차장 | 권선2동 | 경기도 수원시 권선구 권선동 1212 | [18583636](https://place.map.kakao.com/18583636) | 1,800 | [공개 요율](https://car.kimgoon.kr/parking/detail/201-2-000007) · F60 | — | 23 |
| 23 | 수원화물공영차고지(고색) | 평동 | 경기도 수원시 권선구 고색동 551 | [1422897327](https://place.map.kakao.com/1422897327) | 600 | [공개 요율](https://car.kbizin.com/parking/gyeonggi/suwonsi/suwonhwamulgongyeongchagoji-gosaek) · 추가 10분 100원 | 화물차 전용 | 24 |
| 24 | 곡반정동제7공영주차장 | 곡선동 | 경기도 수원시 권선구 곡반정동 652-1 | [320673704](https://place.map.kakao.com/320673704) | 1,800 | [공개 요율](https://car.kbizin.com/parking/gyeonggi/suwonsi/gokbanjeongdongje7gongyeong) · F60 | — | 25 |
| 25 | 곡반정동 제8공영주차장 | 곡선동 | 경기도 수원시 권선구 곡반정동 654-6 | [403051646](https://place.map.kakao.com/403051646) | 1,800 | [공개 요율](https://parking.suwonudc.co.kr/parking/parkingMap) · F60 | — | 26 |
| 26 | 곡반정동 제2공영주차장 | 곡선동 | 경기도 수원시 권선구 곡선로49번길 14-5 | [811595056](https://place.map.kakao.com/811595056) | 1,800 | [공개 요율](https://place.map.kakao.com/811595056) · B30=600 | — | 27 |
| 27 | 구운공원공영주차장 | 구운동 | 경기도 수원시 권선구 구운로14번길 42 | [532713866](https://place.map.kakao.com/532713866) | 1,800 | [공개 요율](https://114.it.kr/place/parking/7827) · 추가 10분 300원 | — | 28 |
| 28 | 역세권1지구 공영주차장 | 서둔동 | 경기도 수원시 권선구 권선로357번길 13 | [1416853003](https://place.map.kakao.com/1416853003) | 3,000 | [공개 요율](https://car.kimgoon.kr/parking/detail/201-2-000008) · 추가 10분 500원 | — | 29 |
| 29 | 수원농수산물도매시장 주차장 | 권선1동 | 경기도 수원시 권선구 권선동 1369 | [24923444](https://place.map.kakao.com/24923444) | 1,200 | [공개 요율](https://place.map.kakao.com/24923444) | — | 30 |
| 30 | 권선지하 공영주차장 | 권선1동 | 경기도 수원시 권선구 권선동 980 | [154011285](https://place.map.kakao.com/154011285) | 1,200 | [공개 요율](https://place.map.kakao.com/154011285) · B30=400 | — | 31 |
| 31 | 수원역환승센터 공영주차장 | 서둔동 | 경기도 수원시 권선구 권선로 445 | [1455048160](https://place.map.kakao.com/1455048160) | 1,200 | [공개 요율](https://place.map.kakao.com/1455048160) | — | 32 |
| 32 | 세류역환승 공영주차장 | 세류2동 | 경기도 수원시 권선구 장지동 50-5 | [18583640](https://place.map.kakao.com/18583640) | 1,800 | [공개 요율](https://parking.suwonudc.co.kr/parking/parkingMap) · F60 | — | 33 |
| 33 | 대황교화물주차장 | 곡선동 | 경기도 수원시 권선구 정조로 224 | [18580282](https://place.map.kakao.com/18580282) | 600 | [공개 요율](https://place.map.kakao.com/18580282) · B30=400 | 화물차 전용 | 34 |
| 34 | 권선구청 주차장 | 서둔동 | 경기도 수원시 권선구 호매실로 12 | [17559455](https://place.map.kakao.com/17559455) | 1,800 | [공개 요율](https://place.map.kakao.com/17559455) | 청사 부설 | 35 |
| 35 | 고등동공영주차장 | 고등동 | 경기도 수원시 팔달구 고등동 57-1 | [2074371697](https://place.map.kakao.com/2074371697) | 3,000 | [공개 요율](https://car.kbizin.com/parking/gyeonggi/suwonsi/godeungdong) | 거주자 우선 표시 | 36 |
| 36 | 카카오T 수원 고등동 주차장 | 고등동 | 경기도 수원시 팔달구 갓매산로86번길 3 | [1385009394](https://place.map.kakao.com/1385009394) | 6,000 | [공개 요율](https://place.map.kakao.com/1385009394) · B10=1000 | — | 37 |
| 37 | 매교동공영주차장 | 매교동 | 경기도 수원시 팔달구 매교동 23 | [20594650](https://place.map.kakao.com/20594650) | 1,200 | [공개 요율](https://place.map.kakao.com/20594650) · B60=1000 | — | 38 |
| 38 | 역마주차장 | 매산동 | 경기도 수원시 팔달구 매산로1가 111 | [300141859](https://place.map.kakao.com/300141859) | 2,000 | [공개 요율](https://place.map.kakao.com/300141859) · B60=2000 | — | 39 |
| 39 | 이룸주차장 | 매산동 | 경기도 수원시 팔달구 매산로1가 114-46 | [1371026346](https://place.map.kakao.com/1371026346) | 3,000 | [공개 요율](https://place.map.kakao.com/1371026346) · B60=3000 | — | 40 |
| 40 | 케이엠파크 NH농협은행수원역지점 주차장 | 매산동 | 경기도 수원시 팔달구 매산로2가 13-3 | [1810398197](https://place.map.kakao.com/1810398197) | 3,000 | [공개 요율](https://place.map.kakao.com/1810398197) · B30=1500 | — | 41 |
| 41 | KT&G코스모수원빌딩 주차장 | 매산동 | 경기도 수원시 팔달구 매산로 37 | [1705586347](https://place.map.kakao.com/1705586347), [1458862190](https://place.map.kakao.com/1458862190) | 6,000 | [공개 요율](https://place.map.kakao.com/1458862190) · B30=3000 | — | 42 |
| 42 | 우리은행 수원역지점 주차장 | 매산동 | 경기도 수원시 팔달구 매산로 25 | [1420403309](https://place.map.kakao.com/1420403309) | 4,000 | [공개 요율](https://place.map.kakao.com/1420403309) | — | 43 |
| 43 | 삼성민영유료주차장 | 매산동 | 경기도 수원시 팔달구 갓매산로52번길 21 | [20517197](https://place.map.kakao.com/20517197) | 3,000 | [공개 요율](https://place.map.kakao.com/20517197) | — | 44 |
| 44 | 수원시청 별관 주차장 | 인계동 | 경기도 수원시 팔달구 효원로 241 | [110453478](https://place.map.kakao.com/110453478) | 2,400 | [공개 요율](https://energy.statnorth.kr/oil/station/시청별관~pk~202-3-000003) · B30=900 | — | 45 |
| 45 | 수원특례시의회 지하주차장 | 인계동 | 경기도 수원시 팔달구 효원로 231 | [1488351110](https://place.map.kakao.com/1488351110) | 2,400 | 사용자 확인 | — | 46 |
| 46 | 인계동 행정복지센터 주차장 | 인계동 | 경기도 수원시 팔달구 장다리로 221 | [83929362](https://place.map.kakao.com/83929362) | 1,800 | 사용자 확인 | — | 47 |
| 47 | 케이엠파크 수원인계동주차장 | 인계동 | 경기도 수원시 팔달구 인계동 1030-1 | [1820351535](https://place.map.kakao.com/1820351535) | 6,000 | [공개 요율](https://place.map.kakao.com/1820351535) · B10=1000 | — | 48 |
| 48 | 백성병원 주차장 | 인계동 | 경기도 수원시 팔달구 인계동 1019-10 | [1233850612](https://place.map.kakao.com/1233850612) | 3,000 | [공개 요율](https://place.map.kakao.com/1233850612) · B30=1500 | — | 49 |
| 49 | KM파크 수원월드컵경기장 달보드레 P1주차장 | 우만1동 | 경기도 수원시 팔달구 월드컵로 310 | [512661696](https://place.map.kakao.com/512661696) | 1,800 | 사용자 확인 | 재단 안내상 달보드레 전용, 경기·행사 시 별도 협의 | 50 |
| 50 | 팔달주차타워 주차장 | 지동 | 경기도 수원시 팔달구 수원천로 254 | [18188204](https://place.map.kakao.com/18188204) | 3,000 | [공개 요율](https://place.map.kakao.com/18188204) · B60=1500 | — | 51 |
| 51 | 지동시장 고객전용 주차장 | 지동 | 경기도 수원시 팔달구 지동 401-19 | [18908476](https://place.map.kakao.com/18908476) | 900 | [공개 요율](https://place.map.kakao.com/18908476) | 시장 고객 전용 | 52 |
| 52 | 화성박물관·팔달구청 주차장 | 행궁동 | 경기도 수원시 팔달구 창룡대로 23 | [17574704](https://place.map.kakao.com/17574704) | 1,800 | [공개 요율](https://place.map.kakao.com/17574704) · F60 | — | 53 |
| 53 | 화서동먹거리촌 공영주차장 | 화서2동 | 경기도 수원시 팔달구 화서동 678-3 | [2135613537](https://place.map.kakao.com/2135613537) | 3,000 | [공개 요율](https://parking.suwonudc.co.kr/parking/parkingMap) · F60 | — | 54 |
| 54 | 다이소 수원화서점 주차장 | 화서2동 | 경기도 수원시 팔달구 화서동 410-1 | [515867508](https://place.map.kakao.com/515867508) | 2,000 | 사용자 확인 | 매장 부설 | 55 |
| 55 | 곡반정동제1공영주차장 | 곡선동 | 경기도 수원시 권선구 곡반정동 524 | [22836518](https://place.map.kakao.com/22836518) | 0 | [공개 요율](https://news.suwon.go.kr/?mode=normal&p=71&page=242&reqIdx=137747273893220324&viewMode=view) | 주간 일반 무료, 야간 거주자 우선 | 56 |
| 56 | 늘푸른공원 주차장1 | 곡선동 | 경기도 수원시 권선구 권선동 1310 | [12519727](https://place.map.kakao.com/12519727) | 0 | [공개 요율](https://dhso.tistory.com/entry/%EC%8B%A0%EB%8F%99%EC%88%98%EB%B3%80%EA%B3%B5%EC%9B%90-%EB%8A%98%ED%91%B8%EB%A5%B8%EA%B3%B5%EC%9B%90-%EC%A3%BC%EC%B0%A8-%EC%A3%BC%EC%B0%A8%EC%9E%A5-%EA%B3%B5%EC%98%81%EC%A3%BC%EC%B0%A8%EC%9E%A5-%EC%A3%BC%EC%B0%A8%EC%9A%94%EA%B8%88-%EC%A3%BC%EC%B0%A8%EB%B9%84) | — | 62 |
| 57 | 롯데마트 권선점 주차장 | 곡선동 | 경기도 수원시 권선구 동수원로 232 | [598625901](https://place.map.kakao.com/598625901) | 4,000 | [공개 요율](https://place.map.kakao.com/598625901) · B30=2000 | 매장 부설 | 63 |
| 58 | 세류1동공영주차장 | 세류1동 | 경기도 수원시 권선구 세류동 224-1 | [11505266](https://place.map.kakao.com/11505266) | 0 | [공개 요율](https://www.suwon.go.kr/web/board/BD_board.view.do?bbsCd=1043&seq=20180612172733899) | 09:00~18:00 일반 무료, 야간 거주자 우선 | 64 |
| 59 | 세류역주차장 | 세류2동 | 경기도 수원시 권선구 정조로 393-1 | [13019889](https://place.map.kakao.com/13019889) | 1,800 | [공개 요율](https://place.map.kakao.com/13019889) · B30=600 | — | 65 |
| 60 | 광교카페거리 제1공영주차장 | 광교1동 | 경기도 수원시 영통구 이의동 1307-3 | [962808384](https://place.map.kakao.com/962808384) | 1,800 | [공개 요율](https://place.map.kakao.com/962808384) · B30=600 | — | 69 |
| 61 | 광교중앙마을 공영주차장 | 원천동 | 경기도 수원시 영통구 원천동 577 | [124015357](https://place.map.kakao.com/124015357) | 1,800 | [공개 요율](https://place.map.kakao.com/124015357) · B30=600 | — | 70 |
| 62 | 광교대학로2공영주차장 | 광교1동 | 경기도 수원시 영통구 이의동 1274 | [1419762242](https://place.map.kakao.com/1419762242) | 1,800 | [공개 요율](https://place.map.kakao.com/1419762242) · B30=600 | — | 71 |
| 63 | 광교홍재도서관 공영주차장 | 광교1동 | 경기도 수원시 영통구 대학로 88 | [901806824](https://place.map.kakao.com/901806824) | 1,800 | [공개 요율](https://place.map.kakao.com/901806824) | — | 72 |
| 64 | 광교엘포트 주차장 | 광교1동 | 경기도 수원시 영통구 광교중앙로 145 | [1813166137](https://place.map.kakao.com/1813166137) | 3,000 | [공개 요율](https://place.map.kakao.com/1813166137) · B10=500 | — | 73 |
| 65 | 롯데몰 광교점 주차장 | 광교1동 | 경기도 수원시 영통구 도청로 10 | [744207624](https://place.map.kakao.com/744207624) | 3,000 | [공개 요율](https://place.map.kakao.com/744207624) · F30 | 매장 부설 | 74 |
| 66 | 광교센트럴프라자 주차장 | 광교1동 | 경기도 수원시 영통구 센트럴타운로 106 | [810335648](https://place.map.kakao.com/810335648) | 3,000 | [공개 요율](https://www.maypureclinic.com/gwanggyo) | — | 77 |
| 67 | 광교대학로1공영주차장 | 광교1동 | 경기도 수원시 영통구 이의동 1260-6 | [302997613](https://place.map.kakao.com/302997613) | 1,800 | [공개 요율](https://place.map.kakao.com/302997613) · B30=600 | — | 78 |
| 68 | 아주대학교병원 지하주차장 | 원천동 | 경기도 수원시 영통구 월드컵로 164 | [2068689609](https://place.map.kakao.com/2068689609) | 3,000 | [공개 요율](https://hosp.ajoumc.or.kr/conts/102002000000000.do) · 환자별 무료·할인 조건 | — | 79 |
| 69 | 아주대학교 주차장 | 원천동 | 경기도 수원시 영통구 월드컵로 206 | [26564895](https://place.map.kakao.com/26564895) | 3,000 | [공개 요율](https://www.ajou.ac.kr/edu/board/notice.do?article.offset=0&articleLimit=10&articleNo=363014&mode=view) · F10; B30=2000 | — | 80 |
| 70 | 매탄1동공영주차장 | 매탄1동 | 경기도 수원시 영통구 매탄동 163-1 | [20515974](https://place.map.kakao.com/20515974) | 1,800 | 사용자 확인 | — | 81 |
| 71 | 매탄2공영주차장 | 매탄2동 | 경기도 수원시 영통구 매탄동 198-86 | [1089335733](https://place.map.kakao.com/1089335733) | 0 | [공개 요율](https://www.nocutnews.co.kr/news/5452568) | 09:00~18:00 일반 무료, 야간 거주자 우선 | 82 |
| 72 | 매봉공영주차장 | 매탄2동 | 경기도 수원시 영통구 동탄원천로1109번길 61 | [1685251570](https://place.map.kakao.com/1685251570) | 1,800 | [공개 요율](https://car.kbizin.com/parking/gyeonggi/suwonsi/maebonggongyeong) · F60 | — | 83 |
| 73 | 매탄공원 공영주차장 | 매탄4동 | 경기도 수원시 영통구 매탄로 185 | [20515975](https://place.map.kakao.com/20515975) | 1,800 | [공개 요율](https://car.kbizin.com/parking/gyeonggi/suwonsi/maetangongwon) · F60 | — | 84 |
| 74 | 구매탄시장 주차장 | 매탄1동 | 경기도 수원시 영통구 매탄동 172-96 | [286494231](https://place.map.kakao.com/286494231) | 800 | 사용자 확인 | — | 85 |
| 75 | 영통구청 주차장 | 매탄3동 | 경기도 수원시 영통구 효원로 407 | [17559466](https://place.map.kakao.com/17559466) | 1,800 | [공개 요율](https://place.map.kakao.com/17559466) · F60 | — | 86 |
| 76 | 매탄4지구 노상주차장 | 매탄3동 | 경기도 수원시 영통구 매탄동 1321 | [854673521](https://place.map.kakao.com/854673521) | 1,800 | [공개 요율](https://place.map.kakao.com/854673521) · B30=600 | — | 87 |
| 77 | 케이엠파크 수원진빌딩 주차장 | 매탄2동 | 경기도 수원시 영통구 중부대로 316 | [923914907](https://place.map.kakao.com/923914907) | 4,500 | [공개 요율](https://place.map.kakao.com/923914907) · B20=1500 | — | 88 |
| 78 | 중앙프라자 주차장 | 매탄3동 | 경기도 수원시 영통구 효원로 397 | [1369206680](https://place.map.kakao.com/1369206680) | 3,000 | [공개 요율](https://place.map.kakao.com/1369206680) | — | 91 |
| 79 | 밀레니엄프라자 주차장 | 매탄3동 | 경기도 수원시 영통구 효원로 393 | [1442644351](https://place.map.kakao.com/1442644351), [172180782](https://place.map.kakao.com/172180782) | 3,000 | [공개 요율](https://place.map.kakao.com/172180782) | — | 92 |
| 80 | 매탄프라자 주차장 | 매탄3동 | 경기도 수원시 영통구 효원로 383 | [1369279613](https://place.map.kakao.com/1369279613) | 3,000 | [공개 요율](https://place.map.kakao.com/1369279613) · B60=2500 | — | 93 |
| 81 | 매탄3동행정복지센터 공영주차장 | 매탄3동 | 경기도 수원시 영통구 매탄동 1279-1 | [382704837](https://place.map.kakao.com/382704837) | 0 | 사용자 확인 | — | 96 |
| 82 | 아마노 매탄선일주차장 | 매탄3동 | 경기도 수원시 영통구 매탄로79번길 5-6 | [1353336531](https://place.map.kakao.com/1353336531) | 3,000 | 사용자 확인 | — | 97 |
| 83 | 지성공원 주차장 | 망포2동 | 경기도 수원시 영통구 망포동 755 | [751920653](https://place.map.kakao.com/751920653) | 0 | 사용자 확인 | — | 98 |
| 84 | 정석그린프라자 주차장 | 망포2동 | 경기도 수원시 영통구 태장로 73 | [88247209](https://place.map.kakao.com/88247209) | 6,000 | [공개 요율](https://place.map.kakao.com/88247209) · B10=1000 | — | 99 |
| 85 | 한솔빌딩 주차장 | 영통2동 | 경기도 수원시 영통구 덕영대로 1531 | [818290642](https://place.map.kakao.com/818290642) | 6,000 | 사용자 확인 | — | 100 |
| 86 | LG베스트샵 영통점 민영 주차장 | 영통2동 | 경기도 수원시 영통구 덕영대로 1489 | [1400506873](https://place.map.kakao.com/1400506873) | 6,000 | [공개 요율](https://place.map.kakao.com/1400506873) | — | 102 |
| 87 | 센타프라자 주차장(망포역) | 영통2동 | 경기도 수원시 영통구 영통로217번길 6 | [1940775819](https://place.map.kakao.com/1940775819) | 3,000 | 사용자 확인 | — | 104 |
| 88 | 영통우체국 노상 공영주차장 | 영통2동 | 경기도 수원시 영통구 영통로214번길 3-1 | [27198687](https://place.map.kakao.com/27198687) | 2,400 | [공개 요율](https://place.map.kakao.com/27198687) · B30=900 | — | 107 |
| 89 | 영통2동문화센터 공영주차장 | 영통2동 | 경기도 수원시 영통구 덕영대로1499번길 28 | [177530159](https://place.map.kakao.com/177530159) | 0 | 사용자 확인 | — | 111 |
| 90 | 정자시장 공영주차장 | 정자2동 | 경기도 수원시 장안구 정자동 74-1 | [87740806](https://place.map.kakao.com/87740806) | 900 | [공개 요율](https://place.map.kakao.com/87740806) | — | 112 |
| 91 | 노을공영주차장 | 정자2동 | 경기도 수원시 장안구 정자동 882-4 | [22352491](https://place.map.kakao.com/22352491) | 0 | [공개 요율](https://mobi.114.ai.kr/resident/41111-30-14-1162) | 주간 거주자 우선, 배정 시간 밖 무료 | 113 |
| 92 | 백설 공영주차장 | 정자3동 | 경기도 수원시 장안구 정자천로133번길 26 | [18583647](https://place.map.kakao.com/18583647) | 1,800 | [공개 요율](https://place.map.kakao.com/18583647) | — | 114 |
| 93 | 선일주차타워 | 정자3동 | 경기도 수원시 장안구 대평로90번길 32 | [14967975](https://place.map.kakao.com/14967975) | 2,000 | 사용자 확인 | 민영 | 115 |
| 94 | 경기도의료원 수원병원 주차장 | 정자2동 | 경기도 수원시 장안구 수성로245번길 69 | [27380691](https://place.map.kakao.com/27380691) | 1,200 | [공개 요율](https://place.map.kakao.com/27380691) | 병원 부설, 최초 60분 무료 표시 | 116 |
| 95 | 만석 제1공영주차장 | 송죽동 | 경기도 수원시 장안구 송죽동 286-1 | [18070957](https://place.map.kakao.com/18070957) | 500 | [공개 요율](https://place.map.kakao.com/18070957) | — | 117 |
| 96 | 만석공원 제2공영주차장 | 송죽동 | 경기도 수원시 장안구 송죽동 228 | [17807007](https://place.map.kakao.com/17807007) | 500 | [공개 요율](https://place.map.kakao.com/17807007) | — | 118 |
| 97 | 만석 제3공영주차장 | 송죽동 | 경기도 수원시 장안구 송죽동 318 | [18070964](https://place.map.kakao.com/18070964) | 600 | [공개 요율](https://energy.statnorth.kr/oil/parking/경기/수원시-장안구) · 추가 10분 100원 | — | 119 |
| 98 | 만석공원 제4공영주차장 | 송죽동 | 경기도 수원시 장안구 송죽동 346-6 | [18071123](https://place.map.kakao.com/18071123) | 600 | [공개 요율](https://energy.statnorth.kr/oil/parking/경기/수원시-장안구) · 추가 10분 100원 | — | 120 |
| 99 | 만석공원 제5공영주차장 | 송죽동 | 경기도 수원시 장안구 송죽동 417-23 | [18583638](https://place.map.kakao.com/18583638) | 600 | [공개 요율](https://energy.statnorth.kr/oil/station/만석공원-제5~pk~200-2-000002) · 추가 10분 100원 | — | 121 |
| 100 | 조원1공영주차장 | 조원1동 | 경기도 수원시 장안구 조원동 859-1 | [1848220548](https://place.map.kakao.com/1848220548) | 0 | [공개 요율](https://mobi.114.ai.kr/resident/41111-36-18-53) | 야간 거주자 우선, 배정 시간 밖 무료 | 122 |
| 101 | 조원2공영주차장 | 조원1동 | 경기도 수원시 장안구 조원동 846-5 | [1055236139](https://place.map.kakao.com/1055236139) | 3,000 | 사용자 확인 | 거주자 우선 | 123 |
| 102 | 조원3공영주차장 | 조원1동 | 경기도 수원시 장안구 금당로38번길 58 | [20563630](https://place.map.kakao.com/20563630) | 0 | 사용자 확인 | 거주자 우선 | 124 |
| 103 | 장안구청 주차장 | 조원2동 | 경기도 수원시 장안구 송원로 101 | [791276601](https://place.map.kakao.com/791276601) | 1,800 | [공개 요율](https://place.map.kakao.com/791276601) | 청사 부설 | 125 |
| 104 | 수원종합운동장 주차장 | 조원1동 | 경기도 수원시 장안구 경수대로 893 | [17573105](https://place.map.kakao.com/17573105), [17581183](https://place.map.kakao.com/17581183), [1005548536](https://place.map.kakao.com/1005548536) | 1,800 | [공개 요율](https://place.map.kakao.com/17573105) | 운동장 부설, 동문 대표점 | 126 |
| 105 | 수원종합운동장 실내체육관 주차장 | 조원1동 | 경기도 수원시 장안구 경수대로 893 | [108079104](https://place.map.kakao.com/108079104) | 600 | [공개 요율](https://place.map.kakao.com/108079104) | 실내체육관 지정 핀, 별도 요금 표기 | 127 |
| 106 | 홈플러스 북수원점 주차장 | 조원2동 | 경기도 수원시 장안구 경수대로 930 | [1902943269](https://place.map.kakao.com/1902943269), [597900312](https://place.map.kakao.com/597900312) | 6,000 | [공개 요율](https://place.map.kakao.com/1902943269) | 매장 부설, 최초 30분 무료 표시 | 128 |
| 107 | 영화동공영주차장 | 영화동 | 경기도 수원시 장안구 영화동 230-3 | [1944968284](https://place.map.kakao.com/1944968284) | 1,800 | [공개 요율](https://place.map.kakao.com/1944968284) | 카카오 등록 시설 1곳, 지상·지하 별도 ID 미확인 | 129 |
| 108 | 화홍문공영주차장 | 영화동 | 경기도 수원시 장안구 팔달로 280 | [20565736](https://place.map.kakao.com/20565736) | 1,800 | [공개 요율](https://place.map.kakao.com/20565736) | — | 130 |
| 109 | 율전공영주차장 | 율천동 | 경기도 수원시 장안구 율전동 402-1 | [1911363589](https://place.map.kakao.com/1911363589) | 1,800 | [공개 요율](https://place.map.kakao.com/1911363589) | — | 131 |
| 110 | 율전 제2공영주차장 | 율천동 | 경기도 수원시 장안구 율전동 181-54 | [1944742496](https://place.map.kakao.com/1944742496) | 1,800 | 사용자 확인 | — | 132 |
| 111 | 율전 제3공영주차장 | 율천동 | 경기도 수원시 장안구 서부로 2133 | [1329707356](https://place.map.kakao.com/1329707356) | 1,800 | [공개 요율](https://114.it.kr/place/parking/7837) · 추가 10분 300원 | — | 133 |
| 112 | 성대환승주차장(구) | 율천동 | 경기도 수원시 장안구 율전동 491-16 | [11505268](https://place.map.kakao.com/11505268) | 1,800 | [공개 요율](https://place.map.kakao.com/11505268) | — | 134 |
| 113 | 성균관대역 환승주차장 | 율천동 | 경기도 수원시 장안구 화산로 242 | [15199950](https://place.map.kakao.com/15199950) | 1,200 | [공개 요율](https://place.map.kakao.com/15199950) | — | 135 |
| 114 | 일월수목원 주차장 | 율천동 | 경기도 수원시 장안구 일월로 61 | [1159771905](https://place.map.kakao.com/1159771905) | 333 | [공개 요율](https://www.suwon.go.kr/sw-www/sw-iwarbor/sw-iwarbor-02/sw-iwarbor-02-01/sw-iwarbor-02-01-03.jsp) · 3시간 단위 1,000원 증가를 시간당으로 환산; 최초 3시간 2,000원 | 수목원 부설 | 136 |
| 115 | 롯데마트 천천점 주차장 | 정자3동 | 경기도 수원시 장안구 만석로19번길 25-10 | [26381729](https://place.map.kakao.com/26381729) | 3,000 | [공개 요율](https://place.map.kakao.com/26381729) | 매장 부설 | 137 |
| 116 | 서둔동공영주차장 | 서둔동 | 경기도 수원시 권선구 서호동로14번길 76-23 | [1375906452](https://place.map.kakao.com/1375906452) | 1,500 | 사용자 확인 | 거주자 우선 | 139 |
| 117 | 탑동공영주차장 | 서둔동 | 경기도 수원시 권선구 탑동 864 | [20587950](https://place.map.kakao.com/20587950) | 0 | [공개 요율](https://parkingsms.com/1338#%ED%83%91%EB%8F%99-%EC%A3%BC%EA%B0%84%EB%AC%B4%EB%A3%8C-%EA%B3%B5%EC%98%81-%EC%A3%BC%EC%B0%A8%EC%9E%A5) | 주간 일반 차량 무료, 거주자우선 구획 유의 | 140 |
| 118 | 타임빌라스 수원 주차장 | 서둔동 | 경기도 수원시 권선구 세화로 134 | [1602696172](https://place.map.kakao.com/1602696172), [1552500892](https://place.map.kakao.com/1552500892) | 6,000 | [공개 요율](https://d315x4xj2fs2tq.cloudfront.net/wp-content/uploads/2025/10/16015315/25suwon-ilko_Exhibitor_manual2.pdf) | 매장 부설, 카카오 두 표가 상충하여 행사장 교통 안내 우선 | 141 |
| 119 | 고색역 주차장 | 평동 | 경기도 수원시 권선구 매송고색로 지하 690 | [63759302](https://place.map.kakao.com/63759302) | 1,800 | [공개 요율](https://place.map.kakao.com/63759302) | — | 142 |
| 120 | 산업1단지 거주자 공영주차장 | 평동 | 경기도 수원시 권선구 산업로 85 | [1733516418](https://place.map.kakao.com/1733516418) | 0 | 사용자 확인 | 거주자 우선 | 143 |
| 121 | 카페거리2 거주자우선공영주차장 | 광교1동 | 경기도 수원시 영통구 이의동 1297-1 | [513103058](https://place.map.kakao.com/513103058) | 0 | [공개 요율](https://www.daangn.com/kr/local-profile/%EC%9A%B0%EB%A6%AC%EB%81%BC%EB%A6%AC-%EA%B3%B5%EB%A3%A1%EB%A7%88%EC%9D%84-%EA%B4%91%EA%B5%90%EC%B9%B4%ED%8E%98%EA%B1%B0%EB%A6%AC%EC%A0%90-m1chjfohqwea/) | 평일 주간 일반 개방 시 무료, 야간 거주자 우선 | 146 |
| 122 | 아주대학교병원 제2주차빌딩 | 원천동 | 경기도 수원시 영통구 월드컵로 164 | [17572734](https://place.map.kakao.com/17572734) | 3,000 | [공개 요율](https://hosp.ajoumc.or.kr/conts/102002000000000.do) · 병원 공통 추가 10분 500원 | 병원 부설, 기존 지하주차장과 별동 | 147 |
| 123 | 아주대학교 제3주차빌딩 | 원천동 | 경기도 수원시 영통구 월드컵로 164 | [17574556](https://place.map.kakao.com/17574556) | 3,000 | [공개 요율](https://www.ajou.ac.kr/edu/board/notice.do?article.offset=0&articleLimit=10&articleNo=363014&mode=view) · 대학 일반 방문차량 추가 10분 500원 | 기존 대학 주차장과 별동 | 148 |
| 124 | 남수동 공영주차장(11-61) | 행궁동 | 경기도 수원시 팔달구 남수동 11-61 | [772894337](https://place.map.kakao.com/772894337) | 0 | [공개 요율](https://place.map.kakao.com/772894337) | 거주자 우선 후보, 카카오 현장요금 0원 | 150 |
| 125 | 힐스테이트광교중앙역퍼스트 주차장 | 광교1동 | 경기도 수원시 영통구 도청로66번길 6 | [1744989339](https://place.map.kakao.com/1744989339) | 3,000 | [공개 요율](https://place.map.kakao.com/1744989339) | 건물 부설, 기본 40분 500원 | 152 |
| 126 | 수원컨벤션센터 주차장 | 광교2동 | 경기도 수원시 영통구 광교중앙로 140 | [607983962](https://place.map.kakao.com/607983962) | 3,000 | [공개 요율](https://www.scc.or.kr/parking-2/) | 컨벤션센터 부설 | 165 |
| 127 | 광교 원천호수 공영주차장 | 광교2동 | 경기도 수원시 영통구 하동 1024 | [23736816](https://place.map.kakao.com/23736816) | 600 | [공개 요율](https://www.suwon.go.kr/sw-www/sw-visitsuwon/sw-visitsuwon-01/sw-visitsuwon-01-03.jsp) | 최초 60분 무료 | 166 |
| 128 | 광교 행복한들 공영주차장 | 광교2동 | 경기도 수원시 영통구 하동 1026-1 | [23736818](https://place.map.kakao.com/23736818) | 600 | [공개 요율](https://www.suwon.go.kr/sw-www/sw-visitsuwon/sw-visitsuwon-01/sw-visitsuwon-01-03.jsp) | 최초 60분 무료 | 167 |
| 129 | 신대호수 공영주차장 | 광교2동 | 경기도 수원시 영통구 하동 1008 | [23736814](https://place.map.kakao.com/23736814) | 600 | [공개 요율](https://www.suwon.go.kr/sw-www/sw-visitsuwon/sw-visitsuwon-01/sw-visitsuwon-01-03.jsp) | 최초 60분 무료 | 168 |
| 130 | 갤러리아 광교점 주차장 | 광교2동 | 경기도 수원시 영통구 광교중앙로 124 | [1838998114](https://place.map.kakao.com/1838998114) | 6,000 | [공개 요율](https://place.map.kakao.com/1838998114) | 매장 부설 | 169 |
| 131 | 광교중흥S클래스 어뮤즈스퀘어 주차장 | 광교2동 | 경기도 수원시 영통구 광교호수공원로 277 | [251507210](https://place.map.kakao.com/251507210) | 3,000 | [공개 요율](https://place.map.kakao.com/251507210) | 상업시설 부설, 최초 30분 무료 표시 | 170 |
| 132 | 포레나 광교 민영 주차장 | 광교2동 | 경기도 수원시 영통구 원천동 625-4 | [175631603](https://place.map.kakao.com/175631603) | 3,000 | [공개 요율](https://www.aquaplanet.co.kr/gwanggyo/customer/noticeDetail.do?seq=3101) | 상가 주차장, 아쿠아플라넷 이용 시 무료 지원 조건 | 171 |

## 제외 또는 통합

이 절의 번호는 ID 재부여 전의 후보 번호다.

- 2026-11-17 사용자 확인에 따라 거주자 전용인 #57·#58·#59·#60 곡반정동 제3·4·5·6공영, #67 세류3공영, #68 세류고가 1 공영을 제외했다. 방문객 전용인 #151 한국은행 경기본부 주차장도 제외했다.
- 사용자 요청으로 #138 구운주차장(구운동 899-7)을 제외했다.
- #66 세류2공영주차장은 어울림센터 공사로 2024-03-01 폐지됐다. 공고의 세류동 976-1은 같은 사업에 편입된 인접 필지이며, 옛 주차장 부지의 새 지하주차장 86면은 2026-11-24 개관 예정으로 보도됐다. [수원도시공사 폐지 공고](https://www.suwonpark.co.kr/Guest/NoticeViewNew?page=1&seqNo=44) · [신설 시설 보도](https://files.newsis.com/view/NISX20261110_0003861934)
- 후속 사용자 요청으로 #61 육번가 주차장, #145 명문주차장, #149 매향동거주자 공영주차장을 제외했다.
- #103 노브랜드 수원망포점 주차장 · 망포1동 · 대상 행정동 제외.
- #105 영통공영주차장 · 영통3동 · 대상 행정동 제외.
- #106 영통중앙길노상공영주차장 · 영통3동 · 대상 행정동 제외.
- #108 영통역아이파크 주차장 · 영통3동 · 대상 행정동 제외.
- #109 아폴리스빌딩 주차장 · 영통3동 · 대상 행정동 제외.
- #110 센타프라자 주차장(영통역) · 영통3동 · 대상 행정동 제외.
- #101 망포역아이파크아파트 상가 주차장 · 망포1동 · 대상 행정동 제외.
- 정자1동 행정복지센터 부설, 정자2동 공영(정자동 24-22), 보훈타운 공영, 서둔동 신청사 부설, 수원메쎄, 산업3단지 제3공영, 경기융합타운 공동부설은 카카오에서 같은 주차장 자체의 장소 ID를 확정하지 못했다.
- 영화동은 230-3의 카카오 공영주차장 한 곳을 반영했다. 수성로382번길 24·30의 지상/지하 개별 시설로 확정되는 카카오 주차장 ID는 찾지 못했다.
- 남수동 41-7과 수원화성박물관 주차장은 각각 남수동 공영주차장과 화성박물관·팔달구청 주차장이 등록된 부지에 있어 중복 추가하지 않았다. 남수동 11-61은 별도 반영했다.
- 2026-11-16 사용자 요청으로 제외했다. #19 팔창주차장, #75 힐스테이트광교중앙역 주차장, #76 광교 아이플렉스 주차장, #89 풍성주차장, #90 삼성 유료 민영 주차장, #94 두성주차장, #95 새롬프라자 주차장, #144 오목천역 주차장.
- 광교공영주차장(하광교동)은 지정 행정동 밖이며, 타임빌라스 및 종합운동장 복수 카카오 핀은 동일 시설·운영 단위로 묶었다.
- 이전 후보에는 카카오 주소가 목록 지번과 다른 경우가 있다. 만석공원은 시설 번호와 카카오 핀을 기준으로, 연무대·매향동은 수원시 시설 안내와 카카오 장소 이름을 함께 대조했다.
- 수원 공영 시설 요율은 운영·공개 자료를 참고했다. 최초 무료 시간·기본요금은 시간당 값에 합산하지 않는다.

## 시설 유형 재조사

현재 132곳 중 78곳은 기존 확인값, 45곳은 사용자 제공 분류를 반영한 값, 9곳은 사용자 최종 확인값이다.
도로명·지번 주소와 장소를 대조한 뒤 운영 안내, 준공 자료, 주차면 사진으로 확인했다. 연속지적도와 건물 GIS 원본의 전체 공간 대조는 수행하지 못했다.
지하 주차면이 확인되는 복합 시설은 지하로 기록했다. 주차면 위를 고가도로가 덮는 두 곳은 지붕 있는 야외로 기록했다.
호우특보 판정용으로 지상건물 중 주차전용 시설 10곳을 주차타워·독립 주차빌딩으로 분류했다. 팔달주차타워(#50), 선일주차타워(#93), 아래 준공 근거가 있는 6곳, 아주대학교 제2·제3주차빌딩(#122·#123)이 해당한다. 롯데마트 천천점과 서둔동공영주차장은 건물 부설 주차장으로 기록한다.

| ID | 주차장 | 시설 유형 | 판단 근거 |
|---:|---|---|---|
| 1 | 화성행궁 주차장 | 야외 | 2025년 확장 보도와 현장 사진에서 화성행궁 주차장의 지상 노천 주차면 확인. [근거](https://www.m-economynews.com/mobile/article.html?no=54911) |
| 9 | 우만2동공영주차장 | 주차타워·독립 주차빌딩 | 수원시 준공 자료에 우만동 72-3 주차전용 건물 지상 3층·4단 명시. [근거](https://news.suwon.go.kr/_Ext/news/viewPrint.php?reqIdx=202303060938382621) |
| 10 | 화서시장공영주차장 | 주차타워·독립 주차빌딩 | 수원시 준공 안내에 지상 3층·4단 159면. 팔달로119번길 29의 동명 시설은 지상 3층과 159면으로 대조되며 준공 안내에는 동말로 73-2로 표기. [근거](https://www.suwon.go.kr/web/board/BD_board.view.do?bbsCd=1043&seq=20230925173851005) |
| 17 | 중앙리즈몰 주차장 | 지하 | 팔달구 민방위 비상 대피시설에 정조로 781 중앙니즈몰 지하 2·3층 주차장 명시. [근거](https://paldal.suwon.go.kr/submain_view.asp?TopID=sub03&menuid=sub031801) |
| 18 | 해피니스 주차장 | 지하 | 정조로 735 해피니스 건물 입점시설 방문 안내에 지하 1·2층 주차 가능 명시. [근거](https://officedot.co.kr/bbs/board.php?bo_table=joint_01&wr_id=4326) |
| 24 | 곡반정동제7공영주차장 | 야외 | 시의회 자료의 곡선지구 제180호 92면 지평식과 곡반7의 92면·지상 주차장 운영 자료를 대조. [근거](https://council.suwon.go.kr/viewer/minutes.do?item_sch=5&uid=11522) |
| 25 | 곡반정동 제8공영주차장 | 주차타워·독립 주차빌딩 | 시공사 실적에 해당 주차장 지상 3층 명시. 개별 시설 사진과 동일 시설명 확인. [근거](https://hanwoomul.net/bbs/board.php?bo_table=gall_01&wr_id=19) |
| 26 | 곡반정동 제2공영주차장 | 주차타워·독립 주차빌딩 | 수원시 준공 안내에 곡반정동 제2공영주차장 지상 4층 명시. [근거](https://www.suwon.go.kr/web/board/BD_board.view.do?bbsCd=1043&seq=20170912175550058) |
| 34 | 권선구청 주차장 | 야외 | 수원시 공공시설 안내에서 권선구청 부설 258면 지상 주차장을 확인. [근거](https://www.suwon.go.kr/web/reserv/faci/view.do?seqNo=32) |
| 41 | KT&G코스모수원빌딩 주차장 | 지하 | 매산로 37 코스모수원빌딩 충전기 안내에 지하 1층 주차장 출구 맞은편으로 명시. [근거](https://www.elecvery.com/ko/map/place/60ed0e2a64f5add02eacd78343ce266f) |
| 46 | 인계동 행정복지센터 주차장 | 지하 | 수원시 운영 고시에서 장다리로 221 인계동 행정복지센터 지하주차장 명시. [근거](https://www.suwon.go.kr/web/saeallOfr/BD_ofrView.do?notAncmtMgtNo=155997) |
| 49 | KM파크 수원월드컵경기장 달보드레 P1주차장 | 야외 | 재단의 부설주차장 위치도에서 달보드레 인접 별도 P1 구역을 지상 노천 주차 구획으로 표시. [근거](https://suwonworldcup.gg.go.kr/gg_worldcup_stadium/parking) |
| 52 | 화성박물관·팔달구청 주차장 | 지하 | 창룡대로 23 주차장 이용 안내에 팔달구청 지하·지상 주차 구역을 구분. [근거](https://travel.info-honey.co.kr/16) |
| 54 | 다이소 수원화서점 주차장 | 야외 | 수원화서점 현장 이용 안내에서 건물 옆과 뒤 지상 주차면을 확인. [근거](https://sun31.tistory.com/358) |
| 55 | 곡반정동제1공영주차장 | 주차타워·독립 주차빌딩 | 수원시정연구원 연구보고서에 곡반정동 524 제1공영 지상 3층 및 외관 사진. [근거](https://www.suwon.re.kr/data/file/research_reports/237064964_fKywnlN1_2014_EAB8B0EBB3B8_ECA095EC8898ECA784_EC8898EC9B90EC8B9C_EAB2BDEAB480EC82ACEC9785_ECB694ECA784EBAAA8ED9895_EC97B0EAB5AC_ECB59CECA285EBB3B4EAB3A0EC849C.pdf) |
| 56 | 늘푸른공원 주차장1 | 야외 | 늘푸른공원 동탄원천로 818 일대 주차 방문 자료의 개방 주차면 및 권선동 1310 위치를 대조. [근거](https://dhso.tistory.com/entry/%EC%8B%A0%EB%8F%99%EC%88%98%EB%B3%80%EA%B3%B5%EC%9B%90-%EB%8A%98%ED%91%B8%EB%A5%B8%EA%B3%B5%EC%9B%90-%EC%A3%BC%EC%B0%A8-%EC%A3%BC%EC%B0%A8%EC%9E%A5-%EA%B3%B5%EC%98%81%EC%A3%BC%EC%B0%A8%EC%9E%A5-%EC%A3%BC%EC%B0%A8%EC%9A%94%EA%B8%88-%EC%A3%BC%EC%B0%A8%EB%B9%84) |
| 57 | 롯데마트 권선점 주차장 | 지하 | 롯데마트 권선점 입점 점포의 주차 안내에서 롯데마트 지하주차장 및 지상주차장 구분. [근거](https://www.diningcode.com/profile.php?rid=tLtMsEhADsRi) |
| 58 | 세류1동공영주차장 | 야외 | 수원시정연구원 보고서의 세류동 224-1 공영주차장 부지 항공도와 수원시 확장 공사의 노면 포장·울타리 안내를 대조. [근거](https://www.suwon.re.kr/data/file/research_reports/9a18cb18b51051343b55f6e23616a830_p4KlI1i7_da8c901dcacdcf3509aa476dd8e17ca46ddfcc10.pdf) |
| 60 | 광교카페거리 제1공영주차장 | 야외 | 광교카페거리 제1공영 방문 안내의 사진에서 차단기 뒤 개방된 노천 주차면 확인. [근거](https://carwithmc.tistory.com/152) |
| 61 | 광교중앙마을 공영주차장 | 야외 | 수원도시공사의 지평식 주차장 안내 시스템 사업에 광교중앙마을 46면 명시. [근거](https://ggtimes.co.kr/news/articleView.html?idxno=370747) |
| 63 | 광교홍재도서관 공영주차장 | 지하 | 대학로 88 광교홍재도서관 이용 안내 및 주차장 사진에 지하 2층 주차 확인. [근거](https://www.placeview.co.kr/id/MTY1MDQ4MjM1) |
| 64 | 광교엘포트 주차장 | 지하 | 광교중앙로 145 엘포트몰 방문 글에 첨부된 해당 몰의 지하 주차 현장 사진. [근거](https://fognybong.tistory.com/134) |
| 65 | 롯데몰 광교점 주차장 | 지하 | 수원시 관광 공식 층별 안내에서 도청로 10 롯데아울렛 광교점 지하 2~4층 주차장 명시. [근거](https://www.suwon.go.kr/sw-www/sw-visitsuwon/sw-visitsuwon-04/sw-visitsuwon-04-05/sw-visitsuwon-04-05-01/sw-visitsuwon-04-05-01-04.jsp) |
| 66 | 광교센트럴프라자 주차장 | 지하 | 센트럴타운로 106 센트럴프라자 입점시설의 안내에 지하 및 옥상 주차장 명시. [근거](https://trueselfclass.com/gwanggyo) |
| 67 | 광교대학로1공영주차장 | 야외 | 수원도시공사의 지평식 안내 시스템 사업 대상 광교대학로 49면과 이의동 1260-6 광교대학로 제1의 규모가 일치. [근거](https://ggtimes.co.kr/news/articleView.html?idxno=370747) |
| 71 | 매탄2공영주차장 | 지하 | 수원시 개장 안내에 매탄동 198-86 지하 1층 및 지상 주차장 명시. [근거](https://www.suwon.go.kr/web/board/BD_board.view.do?bbsCd=1043&seq=20201123173437523) |
| 72 | 매봉공영주차장 | 지하 | 동탄원천로1109번길 61 매봉공영 지하주차장 1층 대피소 기록. [근거](https://statnorth.kr/shelters/%EA%B2%BD%EA%B8%B0/%EC%88%98%EC%9B%90%EC%8B%9C-%EC%98%81%ED%86%B5%EA%B5%AC/%EB%A7%A4%EB%B4%89%EA%B3%B5%EC%98%81-%EC%A7%80%ED%95%98%EC%A3%BC%EC%B0%A8%EC%9E%A5-1%EC%B8%B5-22838f40257f) |
| 73 | 매탄공원 공영주차장 | 지하 | 수원시의회 회의록의 지하 조성 기록과 매탄로 185에 운영 중인 매탄공원 공영의 지하 1층 주차장 자료를 교차 확인. [근거](https://council.suwon.go.kr/viewer/minutes.do?uid=13684) |
| 74 | 구매탄시장 주차장 | 야외 | 구매탄전통시장 전용 주차장의 현장 사진 및 노천 주차면 이용 안내. [근거](https://real-book.tistory.com/408) |
| 75 | 영통구청 주차장 | 야외 | 영통구청 방문 주차 안내의 청사 앞 현장 사진에 차단기 후 노천 주차 구획 확인. [근거](https://carwithmc.tistory.com/87) |
| 78 | 중앙프라자 주차장 | 지하 | 효원로 397 중앙프라자 입점 점포 이용 안내의 건물 지하주차장 표기. [근거](https://www.diningcode.com/profile.php?rid=zoi0QEkr7mhI) |
| 79 | 밀레니엄프라자 주차장 | 지하 | 나이스파크 운영사 현장 사진에서 매탄 밀레니엄프라자 명칭과 아래로 이어지는 실내 주차 진입로 확인. [근거](https://app.modu.kr/map?id=261059&type=P) |
| 80 | 매탄프라자 주차장 | 지하 | 효원로 383 매탄프라자 입점 한의원 방문 안내에서 지하 2층까지 주차장 명시. [근거](https://guide.hanicar.co.kr/maetandong/) |
| 81 | 매탄3동행정복지센터 공영주차장 | 야외 | 수원문화지도에 매탄3동 행정복지센터 지상 주차구역이 명시. 지번 1279-1과 동탄원천로881번길 76이 동일 주소. [근거](https://www.swcf.or.kr/swdb/?p=8_view&page=4&reqIdx=202509091454081037&schCate1=F&schCate2=24) |
| 87 | 센타프라자 주차장(망포역) | 지하 | 영통로217번길 6 망포역센타프라자 입점 점포 방문기와 해당 건물에 딸린 지하 주차장 표기. [근거](https://www.diningcode.com/profile.php?rid=XImDKVaLdKvu) |
| 89 | 영통2동문화센터 공영주차장 | 야외 | 영통구청 신설 충전시설 안내에서 영통2동 문화센터 개방형 지상주차장을 명시. [근거](https://yt.suwon.go.kr/_bbsplus/view.asp?bd_gubn=1&code=tbl_bbs_sub0209&no=MTQxMzgg&page=55) |
| 90 | 정자시장 공영주차장 | 야외 | 수원 정자시장 공영 준공 현장 사진과 해당 시장 주차 안내에서 노천 주차 구역 확인. [근거](https://www.ohmynews.com/NWS_Web/View/at_pg.aspx?CNTN_CD=A0002283802) |
| 97 | 만석 제3공영주차장 | 야외 | 수원도시공사 제공 제3공영주차장 사진에서 표지와 노천 주차 구획 확인. [근거](https://www.joongdo.co.kr/web/view.php?key=20190301010000020) |
| 101 | 조원2공영주차장 | 야외 | 수원시의회 회의록에서 기존 조원2공영주차장 지평식 운영과 향후 입체화 계획을 구분해 명시. [근거](https://council.suwon.go.kr/viewer/minutes.do?uid=13543) |
| 103 | 장안구청 주차장 | 지하 | 송원로 101 장안구민회관·구청 단지 운영 안내에 지상 129대·지하 306대 주차 명시. [근거](https://swcf.or.kr/swdb/?p=8_view&page=1&reqIdx=202011091053073536&schCate1=F&schCate2=24&schGuType=%EC%9E%A5%EC%95%88%EA%B5%AC) |
| 106 | 홈플러스 북수원점 주차장 | 지하 | 경수대로 930 홈플러스 북수원점 지하 1~2층 주차장이 민방위대피소에 등재. [근거](https://statnorth.kr/shelters/%EA%B2%BD%EA%B8%B0/%EC%88%98%EC%9B%90%EC%8B%9C-%EC%9E%A5%EC%95%88%EA%B5%AC/%EB%B6%81%EC%88%98%EC%9B%90%ED%99%88%ED%94%8C%EB%9F%AC%EC%8A%A4-%EC%A7%80%ED%95%98-12%EC%B8%B5-%EC%A3%BC%EC%B0%A8%EC%9E%A5-6633f3e92517) |
| 107 | 영화동공영주차장 | 지하 | 영화동 230-3 공영주차장 확충 뒤 지상 1층·지하 2층 운영 기록. [근거](https://www.asiatoday.co.kr/kn/view.php?key=20150803010000587) |
| 108 | 화홍문공영주차장 | 야외 | 수원도시공사 운영 안내의 화홍문 현장 사진에서 노천 주차 구획 확인. [근거](https://blog.naver.com/suwon_sudc/223581723222?viewType=pc) |
| 111 | 율전 제3공영주차장 | 지붕 있는 야외 | 밤밭고가차도 하부에 해당 주차장이 조성됨. 상부 도로 구조물이 주차면을 덮는 개방형으로 분류. [근거](https://biz.heraldcorp.com/article/10387634) |
| 113 | 성균관대역 환승주차장 | 주차타워·독립 주차빌딩 | 수원시 준공 기사에 화산로 242 신설 환승주차장 지상 3층 4단 주차전용 건물 명시. [근거](https://www.suwon.go.kr/web/board/BD_board.view.do?bbsCd=1043&seq=20190523153815444) |
| 115 | 롯데마트 천천점 주차장 | 지상건물 | 만석로19번길 25-10 롯데마트 천천점 층별 안내에서 2~6층 주차장 명시. [근거](https://jisikbot.tistory.com/1516) |
| 116 | 서둔동공영주차장 | 지상건물 | 서호동로14번길 76-23 벌터체육문화센터와 동일 주소의 지상 2층 실내 주차 공간을 대조. [근거](https://www.elecvery.com/ko/map/place/3EA3AFD77D462848BA46556B9DACFC4C?placePath=%2Freview) |
| 118 | 타임빌라스 수원 주차장 | 지하 | 세화로 134 타임빌라스 수원 이용 안내 사진에서 지하 2층 주차면 확인. [근거](https://place.tripmate.co.kr/ko/detail.php?contentId=3427162&contentTypeId=12) |
| 124 | 남수동 공영주차장(11-61) | 야외 | 수원도시공사 스마트공유주차 시설 카드의 남수동 11-61 주소, 구획도와 노천 주차면 사진 일치. [근거](https://parkroad.suwonudc.co.kr/swpm_gis/swpm.htm) |
| 125 | 힐스테이트광교중앙역퍼스트 주차장 | 지하 | 한국무역보험공사 내방 안내에 힐스테이트광교중앙역퍼스트 지하 4~5층 주차장 명시. [근거](https://ksure.or.kr/rh-kr/cntnts/i-92/web.do) |
| 126 | 수원컨벤션센터 주차장 | 지하 | 수원도시공사 공식 현황에서 광교중앙로 140 지하 1층·2층 주차면과 지상 하역장을 구분. [근거](https://www.suwonudc.co.kr/park/PageLink.do?link=forward%3A%2FPageContent.do&menuNo=090000&subMenuNo=090100) |
| 127 | 광교 원천호수 공영주차장 | 지하 | 광교호수로 75 원천호수 EV 시설 안내에 지하주차장 입구와 지상 충전구역 구분. 방문 자료에서 실내·실외 주차면 사진 확인. [근거](https://car.bebop81.com/ev-charging/gyeonggi/41110/31014630/) |
| 130 | 갤러리아 광교점 주차장 | 지하 | 광교 갤러리아 방문 자료에서 지하 1~6층 주차층 명시 및 현장 사진. [근거](https://carwithmc.tistory.com/222) |
| 131 | 광교중흥S클래스 어뮤즈스퀘어 주차장 | 지하 | 사용자 방문 안내 및 입점 점포 안내에 어뮤즈스퀘어 상가 지하 2~3층 주차장 명시. [근거](https://carwithmc.tistory.com/171) |
| 132 | 포레나 광교 민영 주차장 | 지하 | 포레나광교 상가 입점 점포 주소·방문 안내에 상가동 지하주차장과 S·A 주차구역 명시. [근거](https://superchart.com/ko/%40between-meal-stops/gwanggyo-gift-shop-parking-dessert-prices/) |

### 사용자 제공 분류 반영 45곳

이름과 주소를 기존 DB 및 공개 장소 자료와 대조했다. 주차면 구조를 별도 자료로 확인할 수 없는 경우 사용자 제공 분류를 근거로 기록했다.

| ID | 주차장 | 시설 유형 | 근거 |
|---:|---|---|---|
| 4 | 남수동 공영주차장 | 야외(지붕 없음) | 창룡대로26번길 19와 남수동 41-7이 동일한 63면 공영주차장으로 확인된다. 제보에서 인접 거주자 주차장(#124)과 구분해 이 구획을 노천으로 분류했다. [자료 1](https://life.ttpk.co.kr/parking/15131) · [자료 2](https://www.swmedia.or.kr/227/contents.do) · [자료 3](https://place.map.kakao.com/24923464) |
| 5 | 선경도서관 주차장 | 야외(지붕 없음) | 사용자 제공 조사 결과의 주차장명과 주소를 DB 및 공개 장소 자료와 대조해 노천 야외 유형을 반영했다. [자료 1](https://www.suwonlib.go.kr/sk/html/06_info/info05.asp) · [자료 2](https://place.map.kakao.com/834448147) |
| 11 | 꽃뫼환승 공영주차장 | 야외(지붕 없음) | 사용자 제공 조사 결과의 주차장명과 주소를 DB 및 공개 장소 자료와 대조해 노천 야외 유형을 반영했다. [자료 1](https://life.ttpk.co.kr/parking/15130) · [자료 2](https://place.map.kakao.com/11495117) |
| 12 | 인계동주택 공영주차장 | 야외(지붕 없음) | 사용자 제공 조사 결과의 주차장명과 주소를 DB 및 공개 장소 자료와 대조해 노천 야외 유형을 반영했다. [자료 1](https://energy.statnorth.kr/oil/parking/%EA%B2%BD%EA%B8%B0/%EC%88%98%EC%9B%90%EC%8B%9C-%ED%8C%94%EB%8B%AC%EA%B5%AC/%EC%9D%B8%EA%B3%84%EB%8F%99) · [자료 2](https://place.map.kakao.com/20563003) |
| 13 | 인계 공영주차장 | 야외(지붕 없음) | 사용자 제공 조사 결과의 주차장명과 주소를 DB 및 공개 장소 자료와 대조해 노천 야외 유형을 반영했다. [자료 1](https://place.map.kakao.com/11505264) |
| 14 | 한우물주차장 | 야외(지붕 없음) | 사용자 제공 조사 결과의 주차장명과 주소를 DB 및 공개 장소 자료와 대조해 노천 야외 유형을 반영했다. [자료 1](https://app.modu.kr/p/110708) · [자료 2](https://place.map.kakao.com/20593324) |
| 15 | 가온주차장 | 야외(지붕 없음) | 사용자 제공 조사 결과의 주차장명과 주소를 DB 및 공개 장소 자료와 대조해 노천 야외 유형을 반영했다. [자료 1](https://bluesquare.app/parking/40627/) · [자료 2](https://place.map.kakao.com/768258493) |
| 16 | 운호 민영주차장 | 야외(지붕 없음) | 사용자 제공 조사 결과의 주차장명과 주소를 DB 및 공개 장소 자료와 대조해 노천 야외 유형을 반영했다. [자료 1](https://bluesquare.app/parking/40639/) · [자료 2](https://place.map.kakao.com/1559369737) |
| 19 | 동선유료주차장 | 야외(지붕 없음) | 사용자 제공 조사 결과의 주차장명과 주소를 DB 및 공개 장소 자료와 대조해 노천 야외 유형을 반영했다. [자료 1](https://place.map.kakao.com/1180509001) |
| 20 | 제일주차장 | 야외(지붕 없음) | 사용자 제공 조사 결과의 주차장명과 주소를 DB 및 공개 장소 자료와 대조해 노천 야외 유형을 반영했다. [자료 1](https://bluesquare.app/parking/40622/) · [자료 2](https://place.map.kakao.com/16319841) |
| 22 | 터미널 공영주차장 | 야외(지붕 있음) | 권선동 1212의 동명 항목과 고가 밑 터미널 주차장의 지번·운영 시간이 일치한다. 제보에 따라 고가 상판이 주차면을 덮는 개방형 구조로 분류했다. [자료 1](https://parkingsms.com/host/post.php?bo_table=ecd23fab&wr_id=1346) · [자료 2](https://v.daum.net/v/FU4A4UOcND) · [자료 3](https://place.map.kakao.com/18583636) |
| 28 | 역세권1지구 공영주차장 | 야외(지붕 없음) | 공개 자료의 권선로357번길 13·서둔동 393과 동일한 100면 노외 공영주차장이다. 제보에서 DB 주소의 지상 평면·무지붕으로 분류해 반영했다. [자료 1](https://energy.statnorth.kr/oil/station/%EC%97%AD%EC%84%B8%EA%B6%8C1%EC%A7%80%EA%B5%AC-%EA%B3%B5%EC%98%81~kp~16257-99999-00010-00-1) · [자료 2](https://life.ttpk.co.kr/parking/15123) · [자료 3](https://place.map.kakao.com/1416853003) |
| 32 | 세류역환승 공영주차장 | 야외(지붕 없음) | 장지동 50-5의 환승주차장 제보를 적용했다. 정조로 393-1의 세류역주차장(#59)과 구분했다. [자료 1](https://bluesquare.app/parking/39655/) · [자료 2](https://place.map.kakao.com/18583640) |
| 33 | 대황교화물주차장 | 야외(지붕 없음) | 사용자 제공 조사 결과의 주차장명과 주소를 DB 및 공개 장소 자료와 대조해 노천 야외 유형을 반영했다. [자료 1](https://life.ttpk.co.kr/parking/15119) · [자료 2](https://place.map.kakao.com/18580282) |
| 35 | 고등동공영주차장 | 야외(지붕 없음) | 사용자 제공 조사 결과의 주차장명과 주소를 DB 및 공개 장소 자료와 대조해 노천 야외 유형을 반영했다. [자료 1](https://parking.suwonudc.co.kr/parking/parkingMap) · [자료 2](https://place.map.kakao.com/2074371697) |
| 36 | 카카오T 수원 고등동 주차장 | 야외(지붕 없음) | 사용자 제공 조사 결과의 주차장명과 주소를 DB 및 공개 장소 자료와 대조해 노천 야외 유형을 반영했다. [자료 1](https://bluesquare.app/parking/42529/) · [자료 2](https://place.map.kakao.com/1385009394) |
| 37 | 매교동공영주차장 | 야외(지붕 없음) | 사용자 제공 조사 결과의 주차장명과 주소를 DB 및 공개 장소 자료와 대조해 노천 야외 유형을 반영했다. [자료 1](https://fcpk.purpleo.co.kr/view/9656) · [자료 2](https://place.map.kakao.com/20594650) |
| 38 | 역마주차장 | 야외(지붕 없음) | 사용자 제공 조사 결과의 주차장명과 주소를 DB 및 공개 장소 자료와 대조해 노천 야외 유형을 반영했다. [자료 1](https://bluesquare.app/parking/39610/) · [자료 2](https://place.map.kakao.com/300141859) |
| 39 | 이룸주차장 | 야외(지붕 없음) | 사용자 제공 조사 결과의 주차장명과 주소를 DB 및 공개 장소 자료와 대조해 노천 야외 유형을 반영했다. [자료 1](https://bluesquare.app/parking/42572/) · [자료 2](https://place.map.kakao.com/1371026346) |
| 40 | 케이엠파크 NH농협은행수원역지점 주차장 | 야외(지붕 없음) | 사용자 제공 조사 결과의 주차장명과 주소를 DB 및 공개 장소 자료와 대조해 노천 야외 유형을 반영했다. [자료 1](https://bluesquare.app/parking/42672/) · [자료 2](https://place.map.kakao.com/1810398197) |
| 43 | 삼성민영유료주차장 | 야외(지붕 없음) | 사용자 제공 조사 결과의 주차장명과 주소를 DB 및 공개 장소 자료와 대조해 노천 야외 유형을 반영했다. [자료 1](https://bluesquare.app/parking/62127/) · [자료 2](https://place.map.kakao.com/20517197) |
| 47 | 케이엠파크 수원인계동주차장 | 야외(지붕 없음) | 사용자 제공 조사 결과의 주차장명과 주소를 DB 및 공개 장소 자료와 대조해 노천 야외 유형을 반영했다. [자료 1](https://app.modu.kr/p/260240) · [자료 2](https://place.map.kakao.com/1820351535) |
| 51 | 지동시장 고객전용 주차장 | 야외(지붕 없음) | 제보에서 DB 지번 401-19의 시장 고객전용 주차면을 지상 평면·무지붕으로 확인했다. 고객전용 주차장 방문 자료의 입구·주차면 기록과 대조했다. [자료 1](https://pinkpig2019.tistory.com/entry/%EC%88%98%EC%9B%90-%EC%88%9C%EB%8C%80%EA%B3%B1%EC%B0%BD%ED%83%80%EC%9A%B4-%EB%B0%A9%EB%AC%B8%EC%8B%9C-%EC%9D%B4%EC%9A%A9%ED%95%98%EA%B8%B0-%ED%8E%B8%ED%95%9C-%EC%A7%80%EB%8F%99%EC%8B%9C%EC%9E%A5-%EC%A3%BC%EC%B0%A8%EC%9E%A5-%EC%9D%B4%EC%9A%A9%EA%B8%88%EC%95%A1?category=1048980) · [자료 2](https://app.modu.kr/p/268790) · [자료 3](https://www.suwon.go.kr/sw-www/deptHome/dep_eco/eco12/eco02-01_08.jsp) · [자료 4](https://5iljang.ddolmang.com/market/suwon-jidong) · [자료 5](https://place.map.kakao.com/18908476) |
| 59 | 세류역주차장 | 야외(지붕 없음) | 사용자 제공 조사 결과의 주차장명과 주소를 DB 및 공개 장소 자료와 대조해 노천 야외 유형을 반영했다. [자료 1](https://bluesquare.app/parking/35536/) · [자료 2](https://place.map.kakao.com/13019889) |
| 62 | 광교대학로2공영주차장 | 야외(지붕 없음) | 수원시정연구원 자료의 이의동 1274 공영 35면과 장소를 대조하고 제보 유형을 반영했다. 제1공영은 이의동 1260-6의 49면 시설이다. [자료 1](https://www.suwon.re.kr/data/file/research_reports/3535263116_yPkuZd9e_aa3e0e4e8cf73668a67e1b007d91de832b32e6ed.pdf) · [자료 2](https://www.suwonudc.co.kr/park/PageLink.do?link=forward%3A%2FPageContent.do&menuNo=010000&subMenuNo=010600&thirdMenuNo=010602) · [자료 3](https://place.map.kakao.com/1419762242) |
| 70 | 매탄1동공영주차장 | 야외(지붕 없음) | 공개 기록과 제보에 함께 나온 매탄동 163-1의 노외 공영주차장을 대상으로 제보의 지상 평면·무지붕 구조를 반영했다. [자료 1](https://festival.ttpk.co.kr/parking/7101) · [자료 2](https://place.map.kakao.com/20515974) |
| 82 | 아마노 매탄선일주차장 | 야외(지붕 없음) | 사용자 제공 조사 결과의 주차장명과 주소를 DB 및 공개 장소 자료와 대조해 노천 야외 유형을 반영했다. [자료 1](https://bluesquare.app/parking/40169/) · [자료 2](https://place.map.kakao.com/1353336531) |
| 83 | 지성공원 주차장 | 야외(지붕 없음) | 사용자 제공 조사 결과의 주차장명과 주소를 DB 및 공개 장소 자료와 대조해 노천 야외 유형을 반영했다. [자료 1](https://statnorth.kr/parks/%EA%B2%BD%EA%B8%B0/%EC%88%98%EC%9B%90%EC%8B%9C-%EC%98%81%ED%86%B5%EA%B5%AC/%EC%A7%80%EC%84%B1-ae4c16690d89) · [자료 2](https://place.map.kakao.com/751920653) |
| 91 | 노을공영주차장 | 야외(지붕 없음) | 사용자 제공 조사 결과의 주차장명과 주소를 DB 및 공개 장소 자료와 대조해 노천 야외 유형을 반영했다. [자료 1](https://bluesquare.app/parking/38619/) · [자료 2](https://place.map.kakao.com/22352491) |
| 92 | 백설 공영주차장 | 야외(지붕 없음) | 정자천로133번길 26의 백설공영 제보를 반영했다. 옆 행정복지센터 부설은 별도 시설이다. [자료 1](https://www.swcf.or.kr/swdb/?p=8&page=1&page=6) · [자료 2](https://energy.statnorth.kr/oil/station/%EB%B0%B1%EC%84%A4%EA%B3%B5%EC%98%81~pk~200-2-000003) · [자료 3](https://place.map.kakao.com/18583647) |
| 95 | 만석 제1공영주차장 | 야외(지붕 없음) | 사용자 제공 조사 결과의 주차장명과 주소를 DB 및 공개 장소 자료와 대조해 노천 야외 유형을 반영했다. [자료 1](https://app.modu.kr/p/224941) · [자료 2](https://place.map.kakao.com/18070957) |
| 96 | 만석공원 제2공영주차장 | 야외(지붕 없음) | 사용자 제공 조사 결과의 주차장명과 주소를 DB 및 공개 장소 자료와 대조해 노천 야외 유형을 반영했다. [자료 1](https://fcpk.purpleo.co.kr/view/9409) · [자료 2](https://place.map.kakao.com/17807007) |
| 98 | 만석공원 제4공영주차장 | 야외(지붕 없음) | 사용자 제공 조사 결과의 주차장명과 주소를 DB 및 공개 장소 자료와 대조해 노천 야외 유형을 반영했다. [자료 1](https://parking.suwonudc.co.kr/parking/parkingMap) · [자료 2](https://place.map.kakao.com/18071123) |
| 99 | 만석공원 제5공영주차장 | 야외(지붕 없음) | 사용자 제공 조사 결과의 주차장명과 주소를 DB 및 공개 장소 자료와 대조해 노천 야외 유형을 반영했다. [자료 1](https://energy.statnorth.kr/oil/station/%EB%A7%8C%EC%84%9D%EA%B3%B5%EC%9B%90-%EC%A0%9C5~pk~200-2-000002) · [자료 2](https://place.map.kakao.com/18583638) |
| 100 | 조원1공영주차장 | 야외(지붕 없음) | 사용자 제공 조사 결과의 주차장명과 주소를 DB 및 공개 장소 자료와 대조해 노천 야외 유형을 반영했다. [자료 1](https://festival.ttpk.co.kr/parking/7323) · [자료 2](https://place.map.kakao.com/1848220548) |
| 102 | 조원3공영주차장 | 야외(지붕 없음) | 사용자 제공 조사 결과의 주차장명과 주소를 DB 및 공개 장소 자료와 대조해 노천 야외 유형을 반영했다. [자료 1](https://festival.ttpk.co.kr/parking/7327) · [자료 2](https://place.map.kakao.com/20563630) |
| 109 | 율전공영주차장 | 야외(지붕 없음) | 사용자 제공 조사 결과의 주차장명과 주소를 DB 및 공개 장소 자료와 대조해 노천 야외 유형을 반영했다. [자료 1](https://bluesquare.app/parking/54288/) · [자료 2](https://place.map.kakao.com/1911363589) |
| 110 | 율전 제2공영주차장 | 야외(지붕 없음) | 제보와 DB의 율전동 181-54를 기준으로 노천 야외 유형을 반영했다. 율전동 435의 동명 사진은 근거에서 제외했다. [자료 1](https://bluesquare.app/parking/39718/) · [자료 2](https://place.map.kakao.com/1944742496) |
| 112 | 성대환승주차장(구) | 야외(지붕 없음) | 사용자 제공 조사 결과의 주차장명과 주소를 DB 및 공개 장소 자료와 대조해 노천 야외 유형을 반영했다. [자료 1](https://energy.statnorth.kr/oil/station/%EC%84%B1%EB%8C%80-%ED%99%98%EC%8A%B9%EA%B5%AC~kp~16257-19199-00008-00-1) · [자료 2](https://place.map.kakao.com/11505268) |
| 114 | 일월수목원 주차장 | 야외(지붕 없음) | 일월로 61 수목원 방문객 주차 안내를 대조하고 제보의 노천 구조를 반영했다. [자료 1](https://www.suwon.go.kr/sw-www/sw-iwarbor/sw-iwarbor-02/sw-iwarbor-02-01/sw-iwarbor-02-01-03.jsp) · [자료 2](https://www.suwon.go.kr/sw-www/sw-iwarbor/sw-iwarbor-01/sw-iwarbor-01-05.jsp) · [자료 3](https://place.map.kakao.com/1159771905) |
| 117 | 탑동공영주차장 | 야외(지붕 없음) | 사용자 제공 조사 결과의 주차장명과 주소를 DB 및 공개 장소 자료와 대조해 노천 야외 유형을 반영했다. [자료 1](https://ksun.suwon.go.kr/excel/parking.asp?MenuID=sub040302&TopID=sub04) · [자료 2](https://place.map.kakao.com/20587950) |
| 119 | 고색역 주차장 | 야외(지붕 없음) | 동일 도로명 주소의 한국철도공사 운영 자료에는 실외 주차장으로 등록돼 있다. 지붕 없음은 제보를 근거로 반영했다. [자료 1](https://platformdodam.com/public-institution-facilities/356) · [자료 2](https://app.modu.kr/p/264330) · [자료 3](https://place.map.kakao.com/63759302) |
| 121 | 카페거리2 거주자우선공영주차장 | 야외(지붕 없음) | 사용자 제공 조사 결과의 주차장명과 주소를 DB 및 공개 장소 자료와 대조해 노천 야외 유형을 반영했다. [자료 1](https://www.suwon.re.kr/data/file/research_reports/3535263116_yPkuZd9e_aa3e0e4e8cf73668a67e1b007d91de832b32e6ed.pdf) · [자료 2](https://place.map.kakao.com/513103058) |
| 128 | 광교 행복한들 공영주차장 | 야외(지붕 없음) | 하동 1026-1의 광교호수공원 제2주차장을 기준으로 제보의 노천 분류를 반영했다. 도서관 지하 시설과 구분했다. [자료 1](https://heykakao.tistory.com/1128) · [자료 2](https://place.map.kakao.com/23736818) |
| 129 | 신대호수 공영주차장 | 야외(지붕 없음) | 하동 1008의 주차장과 지상 충전구역 기록을 대조했다. 노천 유형은 제보를 근거로 입력했다. [자료 1](https://navi-dia.com/stations/JA410168) · [자료 2](https://place.map.kakao.com/23736814) |

### 사용자 최종 확인 유형 9곳

| ID | 주차장 | 시설 유형 |
|---:|---|---|
| 42 | 우리은행 수원역지점 주차장 | 야외(지붕 없음) |
| 48 | 백성병원 주차장 | 야외(지붕 없음) |
| 69 | 아주대학교 주차장 | 야외(지붕 없음) |
| 77 | 케이엠파크 수원진빌딩 주차장 | 지하 |
| 84 | 정석그린프라자 주차장 | 지하 |
| 85 | 한솔빌딩 주차장 | 지하 |
| 86 | LG베스트샵 영통점 민영 주차장 | 야외(지붕 있음) |
| 94 | 경기도의료원 수원병원 주차장 | 야외(지붕 없음) |
| 120 | 산업1단지 거주자 공영주차장 | 야외(지붕 없음) |

## 제보 요금 재검토

현재 132곳의 요금은 공개 근거 114곳, 사용자 확인 18곳이며 테스트 임의 요금은 0곳이다.

최초 무료 시간과 기본요금을 제외하고 추가 요율을 1시간 단위로 환산했다. 곡반정동 제2·7·8공영과 구운공원공영은 기존 시간당 1,800원을 사용한다.
거주자우선 7곳의 0원은 일반 차량에 개방되는 시간에 적용된다. 현재 추천 API는 이 시간 조건을 판정하지 않는다.

| ID | 주차장 | 원/시간 | 적용 근거 |
|---:|---|---:|---|
| 35 | 고등동공영주차장 | 3,000 | 추가 10분 500원. 최초 60분 요금 표기는 자료별 차이가 있어 추가 요율만 사용. [근거](https://car.kbizin.com/parking/gyeonggi/suwonsi/godeungdong) |
| 55 | 곡반정동제1공영주차장 | 0 | 주간 일반 무료, 야간 거주자 배정(월 사용료 적용). [근거](https://news.suwon.go.kr/?mode=normal&p=71&page=242&reqIdx=137747273893220324&viewMode=view) |
| 56 | 늘푸른공원 주차장1 | 0 | 권선늘푸른공원 동탄원천로 818 일대 노외 주차장 무료 이용 안내. [근거](https://dhso.tistory.com/entry/%EC%8B%A0%EB%8F%99%EC%88%98%EB%B3%80%EA%B3%B5%EC%9B%90-%EB%8A%98%ED%91%B8%EB%A5%B8%EA%B3%B5%EC%9B%90-%EC%A3%BC%EC%B0%A8-%EC%A3%BC%EC%B0%A8%EC%9E%A5-%EA%B3%B5%EC%98%81%EC%A3%BC%EC%B0%A8%EC%9E%A5-%EC%A3%BC%EC%B0%A8%EC%9A%94%EA%B8%88-%EC%A3%BC%EC%B0%A8%EB%B9%84) |
| 58 | 세류1동공영주차장 | 0 | 09:00~18:00 일반 무료, 18:00~다음 날 09:00 거주자 우선. [근거](https://www.suwon.go.kr/web/board/BD_board.view.do?bbsCd=1043&seq=20180612172733899) |
| 66 | 광교센트럴프라자 주차장 | 3,000 | 센트럴타운로 106의 기본요금 이후 10분당 500원. 첫 1시간 총액과 시간당 추가 요율은 별개. [근거](https://www.maypureclinic.com/gwanggyo) |
| 71 | 매탄2공영주차장 | 0 | 매탄동 198-86. 09:00~18:00 일반 무료, 이후 거주자 배정. 구조는 지하 1층·지상 3층. [근거](https://www.nocutnews.co.kr/news/5452568) |
| 132 | 포레나 광교 민영 주차장 | 3,000 | 아쿠아플라넷 포레나 광교 주차 안내에 추가 10분 500원. [근거](https://www.aquaplanet.co.kr/gwanggyo/customer/noticeDetail.do?seq=3101) |

### 2026-11-17 추가 반영 4곳

| ID | 주차장 | 원/시간 | 일반 개방 조건과 근거 |
|---:|---|---:|---|
| 91 | 노을공영주차장 | 0 | 정자동 882-4 전체 구획이 주간 거주자우선으로 등록되어 있다. 수원도시공사 운영 안내에 따라 배정 시간 밖에 일반 차량에 무료 개방된다. [시설 자료](https://mobi.114.ai.kr/resident/41111-30-14-1162) · [추가 근거](https://www.suwonpark.co.kr/Residence/GuideGeneralTab1) |
| 100 | 조원1공영주차장 | 0 | 조원동 859-1 전체 구획이 야간 거주자우선으로 등록되어 있다. 수원도시공사 운영 안내에 따라 배정 시간 밖에 일반 차량에 무료 개방된다. [시설 자료](https://mobi.114.ai.kr/resident/41111-36-18-53) · [추가 근거](https://www.suwonpark.co.kr/Residence/GuideGeneralTab1) |
| 117 | 탑동공영주차장 | 0 | 탑동 864의 시간대별 주차 안내에서 주간 무료를 확인했다. 권선구는 같은 지번의 주차장을 거주자우선으로 분류한다. [시설 자료](https://parkingsms.com/1338#%ED%83%91%EB%8F%99-%EC%A3%BC%EA%B0%84%EB%AC%B4%EB%A3%8C-%EA%B3%B5%EC%98%81-%EC%A3%BC%EC%B0%A8%EC%9E%A5) · [추가 근거](https://ksun.suwon.go.kr/excel/parking.asp?MenuID=sub040302&TopID=sub04) |
| 121 | 카페거리2 거주자우선공영주차장 | 0 | 인근 매장 직접 안내와 2026년 현지 방문 자료에서 이의동 1297-1 주차장의 일반 개방 시간대 무료를 확인했다. 2023년 자료의 첫 1시간 1,500원 요금은 현재 일반 개방 요금으로 채택하지 않았다. 일반 개방 종료 시각은 자료마다 차이가 있다. [시설 자료](https://www.daangn.com/kr/local-profile/%EC%9A%B0%EB%A6%AC%EB%81%BC%EB%A6%AC-%EA%B3%B5%EB%A3%A1%EB%A7%88%EC%9D%84-%EA%B4%91%EA%B5%90%EC%B9%B4%ED%8E%98%EA%B1%B0%EB%A6%AC%EC%A0%90-m1chjfohqwea/) · [추가 근거](https://superchart.com/ko/@meal-postcards-gyeonggi/gwanggyo-cafe-street-margherita-burrata-parking/) |

### 사용자 확인 요금 18곳

| ID | 주차장 | 원/시간 | 적용 근거 |
|---:|---|---:|---|
| 49 | KM파크 수원월드컵경기장 달보드레 P1주차장 | 1,800 | 사용자가 달보드레 P1의 시간당 1,800원을 확인했다. |
| 74 | 구매탄시장 주차장 | 800 | 사용자가 구매탄시장 주차장의 1시간 요금을 800원으로 확인했다. 제보한 1시간 값을 그대로 입력했다. |
| 45 | 수원특례시의회 지하주차장 | 2,400 | 사용자가 시간당 2,400원을 확인했다. |
| 46 | 인계동 행정복지센터 주차장 | 1,800 | 사용자가 시간당 1,800원을 확인했다. |
| 54 | 다이소 수원화서점 주차장 | 2,000 | 사용자가 시간당 2,000원을 확인했다. |
| 70 | 매탄1동공영주차장 | 1,800 | 사용자가 시간당 1,800원을 확인했다. |
| 81 | 매탄3동행정복지센터 공영주차장 | 0 | 사용자가 무료를 확인했다. |
| 82 | 아마노 매탄선일주차장 | 3,000 | 사용자가 시간당 3,000원을 확인했다. |
| 83 | 지성공원 주차장 | 0 | 사용자가 무료를 확인했다. |
| 85 | 한솔빌딩 주차장 | 6,000 | 사용자가 시간당 6,000원을 확인했다. |
| 87 | 센타프라자 주차장(망포역) | 3,000 | 사용자가 시간당 3,000원을 확인했다. |
| 89 | 영통2동문화센터 공영주차장 | 0 | 사용자가 무료를 확인했다. |
| 93 | 선일주차타워 | 2,000 | 사용자가 시간당 2,000원을 확인했다. |
| 101 | 조원2공영주차장 | 3,000 | 사용자가 시간당 3,000원을 확인했다. |
| 102 | 조원3공영주차장 | 0 | 사용자가 무료를 확인했다. |
| 110 | 율전 제2공영주차장 | 1,800 | 사용자가 시간당 1,800원을 확인했다. |
| 116 | 서둔동공영주차장 | 1,500 | 사용자가 시간당 1,500원을 확인했다. |
| 120 | 산업1단지 거주자 공영주차장 | 0 | 사용자가 무료를 확인했다. |

## 주차면수 재조사 (2026-11-17)

기존 면수가 비어 있던 100곳 중 76곳을 보완했다. 전체 132곳 중 108곳에 면수가 있고, 24곳은 CSV 및 DB에서 `NULL`이다.

수원도시공사 통합 주차장 안내, 관공서·시설 운영 안내, 전국주차장정보표준데이터, 건축물 정보와 주차 플랫폼을 DB의 주소 및 주차 구획과 대조했다. 건축물 등록 면수에는 전용 구획이 포함될 수 있다. 자료에서 대략적인 수치로 표시한 경우 개별 근거에 명시했다.

| 구 | 주차장 수 | 면수 입력 | 미확인 |
|---|---:|---:|---:|
| 팔달구 | 42 | 33 | 9 |
| 권선구 | 23 | 20 | 3 |
| 영통구 | 41 | 32 | 9 |
| 장안구 | 26 | 23 | 3 |

### 새로 입력한 주차면수

| ID | 주차장 | 면수 | 근거 및 범위 | 자료 |
|---:|---|---:|---|---|
| 1 | 화성행궁 주차장 | 212 | 수원문화재단 관광시설 공식 안내의 화성행궁 주차장. | [자료 1](<https://www.swcf.or.kr/?p=69>) |
| 2 | 연무대주차장 | 122 | 수원시 안내의 매향동 3-17 연무대 주차장. | [자료 1](<https://www.suwon.go.kr/sw-www/sw-visitsuwon/sw-visitsuwon-01/sw-visitsuwon-01-01/sw-visitsuwon-01-01-01.jsp>) |
| 17 | 중앙리즈몰 주차장 | 60 | 정조로 781 중앙니즈몰 건축물 정보의 총 주차면. 모두의주차장에 중앙리즈몰이라는 이름으로 등록된 동일 시설. | [자료 1](<https://cdn.zippoom.com/%EB%B6%80%EB%8F%99%EC%82%B0/%EA%B2%BD%EA%B8%B0-%EC%88%98%EC%9B%90%EC%8B%9C-%ED%8C%94%EB%8B%AC%EA%B5%AC-%ED%8C%94%EB%8B%AC%EB%A1%9C2%EA%B0%80-%EC%A4%91%EC%95%99%EB%8B%88%EC%A6%88%EB%AA%B0/otpr69>), [자료 2](<https://app.modu.kr/p/132983>) |
| 18 | 해피니스 주차장 | 약 120 | 수원시 도시재생 조사에 실린 해피니스 타워 부설주차장 약 120면. 현재 주차장 등록의 주소와 대조했으며 면수는 과거 조사 기준. | [자료 1](<https://www.suwon.go.kr/webcontent/ckeditor/2019/5/15/7da19c24-22c3-455a-9994-fa153aab9505.pdf>), [자료 2](<https://app.modu.kr/p/110702>) |
| 35 | 고등동공영주차장 | 40 | 수원도시공사 운영 자료와 고등동 57-1 등록 주소. | [자료 1](<https://parking.suwonudc.co.kr/>), [자료 2](<https://energy.statnorth.kr/oil/station/%EA%B3%A0%EB%93%B1%EB%8F%99~pk~202-2-000014>) |
| 36 | 카카오T 수원 고등동 주차장 | 35 | 블루스퀘어에서 갓매산로86번길 3의 동일 카카오T 주차장에 표시한 총 면수. | [자료 1](<https://bluesquare.app/parking/42529/>) |
| 37 | 매교동공영주차장 | 32 | 매교동 23의 전국주차장정보표준데이터 주차면수. | [자료 1](<https://fcpk.purpleo.co.kr/view/9656>) |
| 40 | 케이엠파크 NH농협은행수원역지점 주차장 | 13 | NH농협은행 지점과 같은 매산로2가 13-3 필지의 건축물 등록 주차면. | [자료 1](<https://tenant.zaritalk.com/real-residence-review/residence/building/1590685>) |
| 41 | KT&G코스모수원빌딩 주차장 | 128 | KT estate 건물 안내서의 매산로 37 KT&G 수원빌딩 총 주차대수. | [자료 1](<https://www.ktestate.com/resources/pdf/kt%20estate_Leasing%20Flyer_Feb_2026_%EC%99%B8%EB%B6%80%EB%B9%8C%EB%94%A9.pdf>) |
| 42 | 우리은행 수원역지점 주차장 | 18 | 우리은행 수원역지점 건축물 등록상 총 주차대수. | [자료 1](<https://safehomes.kr/risk-map/%EA%B2%BD%EA%B8%B0%EB%8F%84/%EC%88%98%EC%9B%90%EC%8B%9C-%ED%8C%94%EB%8B%AC%EA%B5%AC/%EB%A7%A4%EC%82%B0%EB%A1%9C2%EA%B0%80/%EA%B8%B0%ED%83%80/building/%28%EC%A3%BC%29%EC%9A%B0%EB%A6%AC%EC%9D%80%ED%96%89%EC%88%98%EC%9B%90%EC%97%AD%EC%A7%80%EC%A0%90/10841172914>) |
| 45 | 수원특례시의회 지하주차장 | 190 | 공유수원의 전용 구획 포함 전체 면수. 수원도시공사 실시간 화면의 집계 면수는 151면. | [자료 1](<https://www.suwon.go.kr/sw-www/sw-share/sw-share02/sw-share02-02/sw-share02-02-07.jsp>), [자료 2](<https://parking.suwonudc.co.kr/>) |
| 46 | 인계동 행정복지센터 주차장 | 90 | 수원도시공사 운영 화면과 수원시 재정자료의 전체 면수. 개청 당시 기사에 나온 51면보다 최근 자료를 적용. | [자료 1](<https://parking.suwonudc.co.kr/>), [자료 2](<https://www.suwon.go.kr/common-upload/upload/board/2025/9/4/7a834f9b-c060-4cdd-b175-792f09c110f9.pdf>) |
| 47 | 케이엠파크 수원인계동주차장 | 15 | 모두의주차장에 등록된 인계동 1030-1 케이엠파크의 주차면수. | [자료 1](<https://app.modu.kr/p/260240>) |
| 48 | 백성병원 주차장 | 30 | 백성병원이 의료기관 정보에 공개한 주차면수. | [자료 1](<https://medinics.kr/hospitals/810>) |
| 52 | 화성박물관·팔달구청 주차장 | 368 | 통합 운영되는 화성박물관·팔달구청 주차장 전체 면수. | [자료 1](<https://parking.suwonudc.co.kr/>), [자료 2](<https://pf.kakao.com/_xlxjvPl/113365744>) |
| 53 | 화서동먹거리촌 공영주차장 | 142 | 화서동 678-3의 전국주차장정보표준데이터 주차면수. | [자료 1](<https://energy.statnorth.kr/oil/station/%ED%99%94%EC%84%9C%EB%8F%99%EB%A8%B9%EA%B1%B0%EB%A6%AC%EC%B4%8C~pk~202-2-000015>) |
| 54 | 다이소 수원화서점 주차장 | 26 | 다이소 수원화서점과 같은 화서동 410-1 건물의 등록 주차면. | [자료 1](<https://zippoom.com/%EB%B6%80%EB%8F%99%EC%82%B0/%EA%B2%BD%EA%B8%B0-%EC%88%98%EC%9B%90%EC%8B%9C-%ED%8C%94%EB%8B%AC%EA%B5%AC-%ED%99%94%EC%84%9C%EB%8F%99-410-1/4jyv2l>) |
| 55 | 곡반정동제1공영주차장 | 166 | 권선구 공식 현황에 등재된 곡반정동 524 구획. | [자료 1](<https://ksun.suwon.go.kr/excel/parking.asp?MenuID=sub040302&TopID=sub04>) |
| 57 | 롯데마트 권선점 주차장 | 797 | 동수원로 232 롯데마트 권선점 건물 등록상 총 주차면. | [자료 1](<https://xn--hq1bk10a0wb12g.kr/kiosk-facility/kiosk-l6uh9w/>) |
| 58 | 세류1동공영주차장 | 69 | 권선구 목록의 세류동 224-1 기존 구획은 44면. 이후 수원시가 동일 주차장의 25면 확충을 발표해 확충 후 면수를 입력. | [자료 1](<https://www.suwon.go.kr/web/board/BD_board.view.do?bbsCd=1043&seq=20180612172733899>), [자료 2](<https://ksun.suwon.go.kr/excel/parking.asp?MenuID=sub040302&TopID=sub04>), [자료 3](<https://www.suwon.re.kr/data/file/research_reports/9a18cb18b51051343b55f6e23616a830_p4KlI1i7_da8c901dcacdcf3509aa476dd8e17ca46ddfcc10.pdf>) |
| 59 | 세류역주차장 | 13 | 정조로 393-1 세류역사 건물 등록상 주차면. 인근 세류역환승 공영주차장은 별도 시설. | [자료 1](<https://house.zippoom.com/%EB%B6%80%EB%8F%99%EC%82%B0/%EA%B2%BD%EA%B8%B0-%EC%88%98%EC%9B%90%EC%8B%9C-%EA%B6%8C%EC%84%A0%EA%B5%AC-%EC%9E%A5%EC%A7%80%EB%8F%99-%EC%84%B8%EB%A5%98%EC%97%AD%EC%82%AC/vi7hwh>) |
| 60 | 광교카페거리 제1공영주차장 | 64 | 이의동 1307-3의 광교카페거리 제1공영 구획. | [자료 1](<https://helpkr.starstarlog.com/parking/detail/%EC%B9%B4%ED%8E%98%EA%B1%B0%EB%A6%AC1%EA%B3%B5%EC%98%81-d32f73c3/>), [자료 2](<https://www.suwon.re.kr/data/file/research_reports/3535263116_yPkuZd9e_aa3e0e4e8cf73668a67e1b007d91de832b32e6ed.pdf>) |
| 61 | 광교중앙마을 공영주차장 | 49 | 최근 전국주차장정보표준데이터에서 원천동 577의 광교 대학로 공영으로 등록. DB 이름과 자료 이름이 달라 지번으로 대조. | [자료 1](<https://energy.statnorth.kr/oil/station/%EA%B4%91%EA%B5%90-%EB%8C%80%ED%95%99%EB%A1%9C-%EA%B3%B5%EC%98%81~pk~203-2-000002>) |
| 62 | 광교대학로2공영주차장 | 46 | 최근 전국주차장정보표준데이터에서 이의동 1274의 광교 중앙마을 공영으로 등록. DB 이름과 자료 이름이 달라 지번으로 대조. | [자료 1](<https://energy.statnorth.kr/oil/station/%EA%B4%91%EA%B5%90-%EC%A4%91%EC%95%99%EB%A7%88%EC%9D%84-%EA%B3%B5%EC%98%81~pk~203-2-000003>) |
| 63 | 광교홍재도서관 공영주차장 | 52 | 광교홍재도서관 공식 시설 안내. | [자료 1](<https://www.suwonlib.go.kr/gh/html/06_info/info05.asp>) |
| 65 | 롯데몰 광교점 주차장 | 885 | 롯데시네마 광교아울렛 안내를 인용한 자료의 도청로 10 공용 주차장 지하 2~4층 수용 규모. | [자료 1](<https://xster.tistory.com/417>), [자료 2](<https://01041902024.tistory.com/entry/%EA%B4%91%EA%B5%90%EC%95%84%EC%9A%B8%EB%A0%9B-%EB%A1%AF%EB%8D%B0%EC%8B%9C%EB%84%A4%EB%A7%88-%EC%83%81%EC%98%81%EC%8B%9C%EA%B0%84%ED%91%9C-%EC%95%88%EB%82%B4>) |
| 66 | 광교센트럴프라자 주차장 | 408 | 센트럴타운로 106 광교센트럴프라자 등록 주차면. | [자료 1](<https://tenant.zaritalk.com/real-residence-review/residence/building/53533>) |
| 67 | 광교대학로1공영주차장 | 35 | 최근 전국주차장정보표준데이터에서 이의동 1260-6의 광교1동 공영으로 등록. DB 이름과 자료 이름이 달라 지번으로 대조. | [자료 1](<https://energy.statnorth.kr/oil/station/%EA%B4%91%EA%B5%90-1%EB%8F%99-%EA%B3%B5%EC%98%81~pk~203-2-000001>) |
| 70 | 매탄1동공영주차장 | 89 | 매탄동 163-1의 공공데이터 주차면수. 2016년 등록 자료. | [자료 1](<https://parking.netfilcker.com/detail/18701/%EB%A7%A4%ED%83%841%EA%B3%B5%EC%98%81>) |
| 71 | 매탄2공영주차장 | 70 | 수원시가 발표한 매탄2공영 확대 준공 후 면수. | [자료 1](<https://www.suwon.go.kr/web/board/BD_board.view.do?bbsCd=1043&seq=20201123173437523>), [자료 2](<https://www.nocutnews.co.kr/news/5452568>) |
| 75 | 영통구청 주차장 | 298 | 수원시 통계상 대형차 7면 포함 전체 주차면. 수원도시공사 실시간 화면의 집계는 292면. | [자료 1](<https://www.suwon.go.kr/web/reserv/faci/view.do?seqNo=86>), [자료 2](<https://parking.suwonudc.co.kr/>) |
| 76 | 매탄4지구 노상주차장 | 65 | 수원도시공사 매탄4지구 위탁 구간 전체 면수. DB 지번은 노상 구간의 대표 위치. | [자료 1](<https://www.suwonudc.co.kr/park/PageLink.do?link=forward%3A%2FPageContent.do&menuNo=010000&subMenuNo=010600&thirdMenuNo=010602>), [자료 2](<https://www.placeview.co.kr/id/ODU0NjczNTIx>), [자료 3](<https://app.modu.kr/p/100667>) |
| 77 | 케이엠파크 수원진빌딩 주차장 | 37 | 모두의주차장 중부대로 316 동일 운영사 주차장 등록. | [자료 1](<https://app.modu.kr/map?id=260286&type=P>) |
| 78 | 중앙프라자 주차장 | 49 | 효원로 397 중앙프라자 건축물 등록 주차면. | [자료 1](<https://cdn.zippoom.com/%EB%B6%80%EB%8F%99%EC%82%B0/%EA%B2%BD%EA%B8%B0-%EC%88%98%EC%9B%90%EC%8B%9C-%EC%98%81%ED%86%B5%EA%B5%AC-%EB%A7%A4%ED%83%84%EB%8F%99-%EC%A4%91%EC%95%99%ED%94%84%EB%9D%BC%EC%9E%90/70ubfq>) |
| 79 | 밀레니엄프라자 주차장 | 76 | 효원로 393 밀레니엄프라자 건축물 등록 주차면. | [자료 1](<https://cdn.zippoom.com/%EB%B6%80%EB%8F%99%EC%82%B0/%EA%B2%BD%EA%B8%B0-%EC%88%98%EC%9B%90%EC%8B%9C-%EC%98%81%ED%86%B5%EA%B5%AC-%EB%A7%A4%ED%83%84%EB%8F%99-%EB%B0%80%EB%9E%98%EB%8B%88%EC%97%84%ED%94%84%EB%9D%BC%EC%9E%90/utqhvw>) |
| 80 | 매탄프라자 주차장 | 42 | 효원로 383 매탄프라자 건축물 등록 주차면. | [자료 1](<https://apt.zippoom.com/%EB%B6%80%EB%8F%99%EC%82%B0/%EA%B2%BD%EA%B8%B0-%EC%88%98%EC%9B%90%EC%8B%9C-%EC%98%81%ED%86%B5%EA%B5%AC-%EB%A7%A4%ED%83%84%EB%8F%99-%EB%A7%A4%ED%83%84%ED%94%84%EB%9D%BC%EC%9E%90/wh2fcn/%EB%8B%A8%EC%A7%80%EC%A0%95%EB%B3%B4>) |
| 81 | 매탄3동행정복지센터 공영주차장 | 11 | 수원문화지도에서 매탄3동 행정복지센터 지상 주차장 11면 확인. 장애인 지정석 1면 포함. | [자료 1](<https://www.swcf.or.kr/swdb/?p=8&page=11&page=8>) |
| 82 | 아마노 매탄선일주차장 | 29 | 매탄로79번길 5-6의 선일파앤아이 주차장 공공데이터 등록 면수. DB의 아마노 주차장과 주소 일치. | [자료 1](<https://parking.netfilcker.com/detail/18676/%EC%84%A0%EC%9D%BC%ED%8C%8C%EC%95%A4%EC%95%84%EC%9D%B4>) |
| 84 | 정석그린프라자 주차장 | 22 | 태장로 73 정석그린프라자 건축물 등록상 전체 주차면. | [자료 1](<https://cdn.zippoom.com/%EB%B6%80%EB%8F%99%EC%82%B0/%EA%B2%BD%EA%B8%B0-%EC%88%98%EC%9B%90%EC%8B%9C-%EC%98%81%ED%86%B5%EA%B5%AC-%EB%A7%9D%ED%8F%AC%EB%8F%99-%EC%A0%95%EC%84%9D%EA%B7%B8%EB%A6%B0%ED%94%84%EB%9D%BC%EC%9E%90/wr6c9g>) |
| 85 | 한솔빌딩 주차장 | 10 | 덕영대로 1531 한솔빌딩 건축물 등록상 전체 주차면. | [자료 1](<https://zippoom.com/%EB%B6%80%EB%8F%99%EC%82%B0/%EA%B2%BD%EA%B8%B0-%EC%88%98%EC%9B%90%EC%8B%9C-%EC%98%81%ED%86%B5%EA%B5%AC-%EC%98%81%ED%86%B5%EB%8F%99-976-6/a9sdai>) |
| 87 | 센타프라자 주차장(망포역) | 25 | 망포역 영통로217번길 6 센타프라자 건축물 등록상 전체 주차면. | [자료 1](<https://apt.zippoom.com/%EB%B6%80%EB%8F%99%EC%82%B0/%EA%B2%BD%EA%B8%B0-%EC%88%98%EC%9B%90%EC%8B%9C-%EC%98%81%ED%86%B5%EA%B5%AC-%EC%98%81%ED%86%B5%EB%8F%99-%EB%A7%9D%ED%8F%AC%EC%97%AD%EC%84%BC%ED%83%80%ED%94%84%EB%9D%BC%EC%9E%90/f4ap0r>) |
| 88 | 영통우체국 노상 공영주차장 | 78 | 수원도시공사 영통우체국 노상주차장 운영 화면의 면수. | [자료 1](<https://parking.suwonudc.co.kr/>) |
| 90 | 정자시장 공영주차장 | 43 | 정자시장 상인회장 인터뷰의 시장 주차면과 정자동 74-1 위치 자료. | [자료 1](<https://www.hangyo.com/news/article_list_writer.html?name=%EC%9D%B4%EC%98%81%EA%B4%80+%EA%B5%90%EC%9C%A1%EC%B9%BC%EB%9F%BC%EB%8B%88%EC%8A%A4%ED%8A%B8&page=28&user_no=0>), [자료 2](<https://bluesquare.app/parking/57638/>) |
| 91 | 노을공영주차장 | 36 | 장안구 공식 현황에 등재된 정자동 882-4 노을공영주차장. | [자료 1](<https://jangan.suwon.go.kr/sub_view.asp?menu_id=sub040403>), [자료 2](<https://bluesquare.app/parking/38619/>) |
| 92 | 백설 공영주차장 | 56 | 수원도시공사 백설공영 운영 화면. | [자료 1](<https://parking.suwonudc.co.kr/>) |
| 94 | 경기도의료원 수원병원 주차장 | 124 | 경기도의료원 수원병원 공식 주차 안내에 표시된 총 주차대수. | [자료 1](<https://medical.or.kr/suwon/contentsInfo.do?brd_mgrno=0&menu_no=1156>) |
| 95 | 만석 제1공영주차장 | 76 | 수원도시공사 운영 현황의 만석 제1공영 구획. | [자료 1](<https://parking.suwonudc.co.kr/>) |
| 96 | 만석공원 제2공영주차장 | 61 | 수원도시공사 운영 현황의 만석 제2공영 구획. | [자료 1](<https://parking.suwonudc.co.kr/>) |
| 97 | 만석 제3공영주차장 | 50 | 수원도시공사 운영 현황의 만석 제3공영 구획. | [자료 1](<https://parking.suwonudc.co.kr/>) |
| 98 | 만석공원 제4공영주차장 | 43 | 수원도시공사 운영 현황의 만석 제4공영 구획. | [자료 1](<https://parking.suwonudc.co.kr/>) |
| 99 | 만석공원 제5공영주차장 | 104 | 수원도시공사 운영 현황의 만석 제5공영 구획. | [자료 1](<https://parking.suwonudc.co.kr/>) |
| 100 | 조원1공영주차장 | 22 | 장안구 공식 거주자우선 주차 현황의 조원동 859-1 면수. | [자료 1](<https://jangan.suwon.go.kr/sub_view.asp?menu_id=sub040403>) |
| 101 | 조원2공영주차장 | 43 | 장안구 공식 거주자우선 주차 현황의 조원동 846-5 기존 구획 면수. | [자료 1](<https://jangan.suwon.go.kr/sub_view.asp?menu_id=sub040403>) |
| 102 | 조원3공영주차장 | 16 | 장안구 공식 거주자우선 주차 현황의 조원3공영 기존 구획 면수. | [자료 1](<https://jangan.suwon.go.kr/sub_view.asp?menu_id=sub040403>) |
| 103 | 장안구청 주차장 | 435 | 송원로 101 장안구청·구민회관 공용 주차장 지상 129면과 지하 306면의 합계. | [자료 1](<https://www.swcf.or.kr/swdb/?p=8&page=20&page=22>) |
| 104 | 수원종합운동장 주차장 | 945 | 수원FC 안내를 인용한 2023년 자료의 수원종합운동장 전체 면수(일반 890면, 대형 55면). 체육관 개별 구획은 분리되지 않음. | [자료 1](<https://simplelife100.tistory.com/1122>) |
| 106 | 홈플러스 북수원점 주차장 | 875 | 경수대로 930 홈플러스 북수원점의 전체 등록 주차면. | [자료 1](<https://zippoom.com/%EB%B6%80%EB%8F%99%EC%82%B0/%EA%B2%BD%EA%B8%B0-%EC%88%98%EC%9B%90%EC%8B%9C-%EC%9E%A5%EC%95%88%EA%B5%AC-%EC%A1%B0%EC%9B%90%EB%8F%99-%ED%99%88%ED%94%8C%EB%9F%AC%EC%8A%A4%EB%B6%81%EC%88%98%EC%9B%90%EC%A0%90/3spz8n>) |
| 107 | 영화동공영주차장 | 182 | 수원도시공사가 분리 집계하는 영화동 지하 구획. 현 도로명 수성로382번길 30의 대표 좌표가 DB의 기존 지번 대표점과 약 14m 거리. 지상 30면은 별도. | [자료 1](<https://parking.suwonudc.co.kr/>), [자료 2](<https://energy.statnorth.kr/oil/parking/%EA%B2%BD%EA%B8%B0/%EC%88%98%EC%9B%90%EC%8B%9C-%ED%8C%94%EB%8B%AC%EA%B5%AC>), [자료 3](<https://jusoga.com/b/4111113400102300003000001/%EA%B2%BD%EA%B8%B0%EB%8F%84-%EC%88%98%EC%9B%90%EC%8B%9C-%EC%9E%A5%EC%95%88%EA%B5%AC-%EC%88%98%EC%84%B1%EB%A1%9C382%EB%B2%88%EA%B8%B8-30-%EC%98%81%ED%99%94%EB%8F%99>) |
| 109 | 율전공영주차장 | 72 | 수원도시공사의 율전공영 단독 관제 면수. 율전동 402-1로 기재한 장안구 목록에는 인접 구역을 합친 118면이 실려 있음. | [자료 1](<https://parking.suwonudc.co.kr/>), [자료 2](<https://jangan.suwon.go.kr/sub_view.asp?menu_id=sub040403>), [자료 3](<https://bluesquare.app/parking/54288/>) |
| 111 | 율전 제3공영주차장 | 44 | 수원도시공사 율전 제3공영 운영 화면. | [자료 1](<https://parking.suwonudc.co.kr/>) |
| 112 | 성대환승주차장(구) | 160 | 수원도시공사 성대환승 구주차장 운영 화면. | [자료 1](<https://parking.suwonudc.co.kr/>) |
| 113 | 성균관대역 환승주차장 | 191 | 수원도시공사 신설 성균관대역 환승주차장 운영 화면. | [자료 1](<https://parking.suwonudc.co.kr/>) |
| 114 | 일월수목원 주차장 | 134 | 수원도시공사 일월수목원 방문객 주차장 운영 화면. | [자료 1](<https://parking.suwonudc.co.kr/>) |
| 115 | 롯데마트 천천점 주차장 | 359 | 모두의주차장 롯데마트 천천점 동일 지점의 주차면수. | [자료 1](<https://app.modu.kr/p/263426?guestSeq=1>) |
| 117 | 탑동공영주차장 | 58 | 권선구 공식 현황에 등재된 탑동 864 주차장 면수. | [자료 1](<https://ksun.suwon.go.kr/excel/parking.asp?MenuID=sub040302&TopID=sub04>), [자료 2](<https://festival.ttpk.co.kr/parking/10866>) |
| 118 | 타임빌라스 수원 주차장 | 2,320 | 리뉴얼 이후 행사 안내서의 세화로 134 타임빌라스 수원 주차장 수용 규모. 구 롯데몰 개점 자료도 동일 숫자. | [자료 1](<https://d315x4xj2fs2tq.cloudfront.net/wp-content/uploads/2025/10/16015315/25suwon-ilko_Exhibitor_manual2.pdf>), [자료 2](<https://www.kyeonggi.com/article/201411260615455>) |
| 119 | 고색역 주차장 | 60 | 코레일네트웍스 현황의 고색역 주차장. 역 주소와 주차장 출입구 주소는 운영사 안내와 동일 주차장 등록 정보를 대조. | [자료 1](<https://parking.wedclub.kr/%EC%97%AD%EC%A3%BC%EC%B0%A8%EC%9E%A5/%EA%B3%A0%EC%83%89%EC%97%AD/>), [자료 2](<https://www.knpark.com/resources/knpark_cctv_202502.pdf>), [자료 3](<https://app.modu.kr/p/264330>) |
| 122 | 아주대학교병원 제2주차빌딩 | 약 430 | 아주대학교병원 공식 안내의 의과대학 옆 제2주차빌딩 약 430대. | [자료 1](<https://hosp.ajoumc.or.kr/conts/102002000000000.do>), [자료 2](<https://hosp.ajoumc.or.kr/en/conts/104002000000000.do>) |
| 123 | 아주대학교 제3주차빌딩 | 약 300 | 아주대학교병원 공식 안내의 대학 체육관 옆 제3주차빌딩 약 300대. | [자료 1](<https://hosp.ajoumc.or.kr/conts/102002000000000.do>), [자료 2](<https://hosp.ajoumc.or.kr/en/conts/104002000000000.do>) |
| 124 | 남수동 공영주차장(11-61) | 13 | 수원시정연구원 자료의 남수동 11-61 거주자우선 구획. 남수동 일반 공영주차장과 별도. | [자료 1](<https://www.suwon.re.kr/data/file/research_reports/3535263116_yPkuZd9e_aa3e0e4e8cf73668a67e1b007d91de832b32e6ed.pdf>) |
| 125 | 힐스테이트광교중앙역퍼스트 주차장 | 338 | 모두의주차장 동일 힐스테이트광교중앙역퍼스트 주차장 등록. | [자료 1](<https://app.modu.kr/p/269264>) |
| 126 | 수원컨벤션센터 주차장 | 1,099 | 수원컨벤션센터 주차장 운영 용역 공고의 주차면수. | [자료 1](<https://www.bidpro.co.kr/n0_ipchal/konggo/svc/konggo_view.asp?num=2760223>) |
| 127 | 광교 원천호수 공영주차장 | 396 | 수원도시공사와 광교호수공원 공식 안내의 원천호수 주차장. | [자료 1](<https://parking.suwonudc.co.kr/>), [자료 2](<https://www.gglakepark.or.kr/theme/sample28/html/d4.php>) |
| 128 | 광교 행복한들 공영주차장 | 229 | 수원도시공사와 광교호수공원 공식 안내의 행복한들 주차장. | [자료 1](<https://parking.suwonudc.co.kr/>), [자료 2](<https://www.gglakepark.or.kr/theme/sample28/html/d4.php>) |
| 129 | 신대호수 공영주차장 | 245 | 수원도시공사 신대호수 공영주차장 운영 화면. | [자료 1](<https://parking.suwonudc.co.kr/>) |
| 130 | 갤러리아 광교점 주차장 | 1,295 | 광교중앙로 124 갤러리아 광교점 건축물 등록상 주차면. | [자료 1](<https://cdn.zippoom.com/%EB%B6%80%EB%8F%99%EC%82%B0/%EA%B2%BD%EA%B8%B0-%EC%88%98%EC%9B%90%EC%8B%9C-%EC%98%81%ED%86%B5%EA%B5%AC-%ED%95%98%EB%8F%99-%EA%B0%A4%EB%9F%AC%EB%A6%AC%EC%95%84%EA%B4%91%EA%B5%90/ff0as9>) |

### 주차면수 미확인

| ID | 주차장 | DB 주소 | 조사 결과 |
|---:|---|---|---|
| 14 | 한우물주차장 | 경기도 수원시 팔달구 정조로801번길 32 | 해당 주소·구획에 대한 수용 면수 자료를 찾지 못함. |
| 15 | 가온주차장 | 경기도 수원시 팔달구 창룡대로8번길 28 | 같은 주소의 건축물 자료와 독립 주차장 구획의 면수 범위를 연결하지 못함. |
| 16 | 운호 민영주차장 | 경기도 수원시 팔달구 정조로796번길 12 | 해당 주소·구획에 대한 수용 면수 자료를 찾지 못함. |
| 19 | 동선유료주차장 | 경기도 수원시 팔달구 정조로788번길 10 | 같은 주소의 동선빌딩 주차면 자료는 있으나 DB에 등록된 야외 구획의 면수를 확인하지 못함. |
| 20 | 제일주차장 | 경기도 수원시 팔달구 팔달로2가 70-1 | 해당 주소·구획에 대한 수용 면수 자료를 찾지 못함. |
| 38 | 역마주차장 | 경기도 수원시 팔달구 매산로1가 111 | 해당 주소·구획에 대한 수용 면수 자료를 찾지 못함. |
| 39 | 이룸주차장 | 경기도 수원시 팔달구 매산로1가 114-46 | 해당 주소·구획에 대한 수용 면수 자료를 찾지 못함. |
| 43 | 삼성민영유료주차장 | 경기도 수원시 팔달구 갓매산로52번길 21 | 해당 주소·구획에 대한 수용 면수 자료를 찾지 못함. |
| 51 | 지동시장 고객전용 주차장 | 경기도 수원시 팔달구 지동 401-19 | 지동시장 자체 주차장 50면이라는 2006년 자료는 있으나 현 지번의 고객전용 구획 및 현재 면수와 대조하지 못함. |
| 56 | 늘푸른공원 주차장1 | 경기도 수원시 권선구 권선동 1310 | 같은 공원의 전체 면수와 1주차장 개별 면수를 구분할 수 있는 자료가 없음. |
| 64 | 광교엘포트 주차장 | 경기도 수원시 영통구 광교중앙로 145 | 복합건물 전체 주차대수와 엘포트몰 이용 주차 구획의 면수 범위를 구분할 수 없음. |
| 69 | 아주대학교 주차장 | 경기도 수원시 영통구 월드컵로 206 | 캠퍼스 전체나 개별 주차빌딩 면수와 카카오맵에 등록된 이 야외 구획의 개별 면수를 연결하지 못함. |
| 74 | 구매탄시장 주차장 | 경기도 수원시 영통구 매탄동 172-96 | 해당 주소·구획에 대한 수용 면수 자료를 찾지 못함. |
| 83 | 지성공원 주차장 | 경기도 수원시 영통구 망포동 755 | 같은 방문 자료에 약 15대와 18대가 함께 표기되어 현 구획의 정확한 면수를 확인하지 못함. |
| 86 | LG베스트샵 영통점 민영 주차장 | 경기도 수원시 영통구 덕영대로 1489 | 해당 건물의 등록 면수는 총 59면(옥외 30면)이나 LG베스트샵 민영주차장 구획의 면수는 미확인. |
| 89 | 영통2동문화센터 공영주차장 | 경기도 수원시 영통구 덕영대로1499번길 28 | 같은 주소의 민영 건물 등록과 문화센터 공영구획의 면수 범위를 구분할 수 없음. |
| 93 | 선일주차타워 | 경기도 수원시 장안구 대평로90번길 32 | 해당 주소·구획에 대한 수용 면수 자료를 찾지 못함. |
| 105 | 수원종합운동장 실내체육관 주차장 | 경기도 수원시 장안구 경수대로 893 | 수원종합운동장 전체 면수는 확인했으나 실내체육관 주차장 개별 면수는 미확인. |
| 110 | 율전 제2공영주차장 | 경기도 수원시 장안구 율전동 181-54 | 운영기관이 46면으로 표기한 동명 구획의 주소와 DB의 율전동 181-54가 달라 같은 구획인지 미확인. |
| 116 | 서둔동공영주차장 | 경기도 수원시 권선구 서호동로14번길 76-23 | 벌터체육문화센터 건물 주차 위치는 확인했으나 개별 면수는 미확인. 이전 노외 거주자 구획 자료와 주소가 다름. |
| 120 | 산업1단지 거주자 공영주차장 | 경기도 수원시 권선구 산업로 85 | 같은 지번의 주차장 관련 공사 자료에서 전체 면수를 확인하지 못함. |
| 121 | 카페거리2 거주자우선공영주차장 | 경기도 수원시 영통구 이의동 1297-1 | 수원시정연구원 자료에서 같은 지번 구획을 확인했으나 면수가 기재되어 있지 않음. |
| 131 | 광교중흥S클래스 어뮤즈스퀘어 주차장 | 경기도 수원시 영통구 광교호수공원로 277 | 복합단지 전체 면수와 어뮤즈스퀘어 상가 이용 구획 면수를 분리할 근거가 없음. |
| 132 | 포레나 광교 민영 주차장 | 경기도 수원시 영통구 원천동 625-4 | 복합건물 전체 면수와 민영주차장 이용 구획 면수를 분리할 근거가 없음. |
