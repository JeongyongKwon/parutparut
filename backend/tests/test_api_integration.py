"""외부 통신 및 .env 로딩 없이 실행하는 API/DB 통합 테스트."""
import asyncio
import csv
import json
import sys
import types
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch
from datetime import datetime
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT/'api'))
# 실제 Settings 생성은 .env를 읽으므로 모듈 자체를 테스트 전용 값으로 교체한다.
settings = types.SimpleNamespace(backend_path=str(ROOT), be_db_path=str(ROOT/'data/DB_demo.db'),
    use_mock_routes=False, use_mock_kma=False, kma_service_key='test', use_mock_kakao=False,
    kakao_rest_api_key='test', warning_area_name='수원시', use_mock_warning=True)
module = types.ModuleType('app.core.config'); module.settings=settings
sys.modules['app.core.config']=module
from app.schemas import RecommendRequest
from app.repo.sqlite import SqliteRepo
from app.pipeline import be_pipeline as bp
from app.pipeline import route
from app.clients.kakao_local import KakaoPlace, KakaoError, search_pk6
from app.clients.kma import forecast_slots, KST
from app.clients import be_backend, kma
from database import find_parking

class NoSocketLoop(asyncio.SelectorEventLoop):
    """모의 공급처 테스트 전용: 제한 환경에서 로컬 소켓도 열지 않는다."""
    def __init__(self):
        super().__init__()
        self._selector.select = lambda timeout=None: []
    def _make_self_pipe(self): pass
    def _close_self_pipe(self): pass
    def _write_to_self(self): pass


class IntegrationTests(unittest.IsolatedAsyncioTestCase):
    loop_factory = NoSocketLoop

    async def asyncSetUp(self):
        async def inline(fn, *args, **kwargs): return fn(*args, **kwargs)
        self.thread_patch = patch('asyncio.to_thread', inline)
        self.thread_patch.start()
        self.addCleanup(self.thread_patch.stop)

    async def test_repo_and_details(self):
        repo=SqliteRepo(ROOT/'data/DB_demo.db')
        rows=await repo.list_all(100,0) + await repo.list_all(100,100)
        self.assertEqual(len({r.parking_id for r in rows}), len(rows))
        self.assertEqual(next(r for r in rows if r.parking_id == 2).kakao_id, "17122359")
        self.assertEqual(len(await repo.get_by_kakao_ids(['834448147','18579189'])),1)
        self.assertEqual(await repo.get_many([999,1000]),[])
        self.assertEqual(await repo.get_many([]),[])
        from app.api.parkings import get_parking, list_parkings
        detail=await get_parking(5,repo)
        self.assertNotIn('flood_depth_30y_m',detail.model_dump())
        self.assertNotIn('max_flood_depth_m',detail.model_dump())
        self.assertEqual(detail.urban_flood_30y,0)
        self.assertEqual(len(await list_parkings('5,5',100,0,repo)),1)
        from fastapi import HTTPException
        with self.assertRaises(HTTPException): await get_parking(999,repo)
        with (ROOT/'data/demo_parking.csv').open(encoding='utf-8-sig') as f:
            for raw,row in zip(csv.DictReader(f),rows,strict=True):
                for key,value in row.model_dump().items():
                    if key=='kakao_id':continue
                    if value is None:
                        self.assertEqual(raw[key],'NULL');continue
                    expected=raw[key]
                    if key == "facility_type" and expected == "parking_tower":
                        expected = "parking_building"
                    self.assertEqual(json.loads(expected) if key=='kakao_ids' else str(value),
                                     value if key=='kakao_ids' else str(type(value)(expected)))

    async def test_pipeline_batches_remaining_alias_and_counts(self):
        req=RecommendRequest(origin={'lat':37.26,'lng':127.03},destination={'lat':37.28,'lng':127.01})
        places=[KakaoPlace(kakao_id=str(i),name=str(i),lat=37.28,lng=127.01,distance_m=i) for i in range(1,24)]
        rows={str(i):dict(parking_id=i,fee_per_hour=0,kma_nx=61,kma_ny=121) for i in range(1,23)}
        rows['22']['parking_id']=1
        batches=[]; calls=[]
        async def search(*args):calls.append(args[-1]);return places+places[:2]
        async def find(ids):return {k:rows[k] for k in ids if k in rows}
        async def routes(client,o,d,lots):
            batches.append([l.parking_id for l in lots])
            return {l.parking_id:route.RouteResult(10,100) for l in lots},[]
        async def score(c,w,current,destination,limits):
            good=len({rows[entry["kakao_id"]]["parking_id"] for entry in c})>=20
            excluded=[dict(kakao_id='22', reason='same_parking_alias')] if c else []
            return dict(needs_more_candidates=not good,status='insufficient',recommendations=[],excluded=excluded)
        with patch.object(bp,'search_pk6',search),patch.object(be_backend,'find_parking',find),patch.object(be_backend,'score',score),patch.object(bp,'fetch_many',routes),patch.object(bp,'_weather_rows',AsyncMock(return_value=([],False))):
            out=await bp.run_be(req,None,37.28,127.01)
        self.assertEqual(batches, [['1', '22', *map(str, range(2, 11))], list(map(str, range(11, 21)))])
        self.assertEqual(calls,[600])
        self.assertEqual(out.excluded_counts,{'same_parking_alias':1,'db_unregistered':1})
        self.assertEqual(len(out.excluded),sum(out.excluded_counts.values()))

    async def test_empty_expansion_failure(self):
        req=RecommendRequest(origin={'lat':37.26,'lng':127.03},destination={'lat':37.28,'lng':127.01},preferences={'max_walk_m':50})
        calls=[]
        async def search(*a):calls.append(a[-1]);return []
        with patch.object(bp,'search_pk6',search):out=await bp.run_be(req,None,37.28,127.01)
        self.assertEqual(calls,list(range(600,2001,200)))
        self.assertEqual((out.status,out.count,out.shortfall,out.needs_more_candidates),('insufficient',0,5,False))
        with patch.object(bp,'search_pk6',AsyncMock(side_effect=KakaoError('test'))):out=await bp.run_be(req,None,37.28,127.01)
        self.assertEqual(out.termination_reason,'search_failed')

    async def test_real_scoring_warning_and_three_stop(self):
        req=RecommendRequest(origin={'lat':37.26,'lng':127.03},destination={'lat':37.28,'lng':127.01})
        data=list(find_parking(["1530033100", "1445166892", "834448147", "18188204",
                               "14967975", "1194784629"],
                               ROOT/'data/DB_demo.db').values())
        places=[KakaoPlace(kakao_id=r['kakao_ids'][0],name=r['name'],lat=r['latitude'],lng=r['longitude'],distance_m=i) for i,r in enumerate(data)]
        async def routes(client, origin, destination, lots):
            return {lot.parking_id: route.RouteResult(10, 100, "kakao", "kakao", "kakao")
                    for lot in lots}, []
        async def kma_data(client, op, base_date, base_time, nx, ny):
            if op == "getUltraSrtNcst":
                return [{"category": "RN1", "obsrValue": "0"}]
            return [{"category": "RN1", "fcstDate": "20261106", "fcstTime": f"{hour:02d}00",
                     "fcstValue": "0"} for hour in range(10, 16)]

        with (
            patch.object(bp, "search_pk6", AsyncMock(return_value=places)),
            patch.object(bp, "fetch_many", routes),
            patch.object(bp, "_warning_status", AsyncMock(return_value=("advisory", {"area": "수원시"}))),
            patch.object(kma, "_get", kma_data),
            patch.object(kma, "datetime") as clock,
            patch.dict(kma._cache, clear=True),
        ):
            clock.now.return_value = datetime(2026, 11, 6, 10, 20, tzinfo=KST)
            out = await bp.run_be(req, None, 37.28, 127.01)
            grid = (data[0]["kma_nx"], data[0]["kma_ny"])
            cached = await kma.fetch_weather_grid(None, *grid)
            self.assertEqual(cached.forecast_mm, [0, 0, 0])
            self.assertEqual(len(cached.raw_values["forecast"]), 6)
            clock.now.return_value = datetime(2026, 11, 6, 11, 0, tzinfo=KST)
            self.assertIsNot(await kma.fetch_weather_grid(None, *grid), cached)
        self.assertEqual(out.count,3)
        self.assertFalse(out.needs_more_candidates)
        self.assertEqual(out.status,'insufficient')
        self.assertFalse(out.meta.degraded)
        self.assertEqual(out.meta.warnings, [])
        self.assertEqual({item.parking_id: item.reason_codes for item in out.excluded}, {
            17: ["underground_warning"],
            50: ["river_adjacent_warning", "parking_tower_warning"],
            93: ["parking_tower_warning"],
        })
        self.assertEqual([item.parking_id for item in out.top3], [item.parking_id for item in out.recommendations])
        self.assertEqual(out.requested_count, 5)
        for item in out.recommendations + out.excluded:
            self.assertNotIn("raw_values", item.risk["weather_metadata"])

    async def test_first_entrance_over_limit_uses_other_entrance(self):
        aliases = ("834448147", "18579189")
        places = [
            KakaoPlace(kakao_id=alias, name="선경도서관 주차장", lat=37.28, lng=127.01, distance_m=i)
            for i, alias in enumerate(aliases)
        ]
        req = RecommendRequest(origin={"lat": 37.26, "lng": 127.03}, destination={"lat": 37.28, "lng": 127.01},
                               preferences={"max_walk_m": 100})

        async def routes(client, origin, destination, lots):
            return {lot.parking_id: route.RouteResult(10, 200 if lot.parking_id == aliases[0] else 50)
                    for lot in lots}, []

        async def clear_weather(client, grids, simulate, warnings, warning_level, warning_metadata):
            return [{"nx": nx, "ny": ny, "weather": {"current_mm_h": 0, "forecast_mm_h": [0, 0, 0],
                                                     "warning_level": "none"}} for nx, ny in grids], False

        with (patch.object(bp, "search_pk6", AsyncMock(return_value=places)),
              patch.object(bp, "fetch_many", routes), patch.object(bp, "_weather_rows", clear_weather),
              patch.object(bp, "_warning_status", AsyncMock(return_value=("none", {})))):
            out = await bp.run_be(req, None, 37.28, 127.01)
        self.assertEqual([r.kakao_id for r in out.recommendations], [aliases[1]])
        self.assertEqual(out.excluded_counts, {"walking_distance_m_limit": 1})

    async def test_route_partial_fallback(self):
        route._cache.clear()
        lot=types.SimpleNamespace(parking_id=1,latitude=37.28,longitude=127.01)
        with patch.object(route.kakao_route,'drive',AsyncMock(return_value=(1000,600))),patch.object(route.kakao_route,'walk',AsyncMock(side_effect=KakaoError('fail'))):
            result,errors=await route.fetch_many(None,(37.26,127.03),(37.281,127.01),[lot])
        r=result[1]
        self.assertEqual(r.drive_min,10)
        self.assertEqual(r.walk_m,route.estimate(lot,(37.26,127.03),(37.281,127.01)).walk_m)
        self.assertEqual((r.driving_source,r.walking_source),('kakao','estimate'))
        self.assertTrue(errors)

    async def test_price_counts_and_zero_candidates(self):
        req=RecommendRequest(origin={'lat':37.26,'lng':127.03},destination={'lat':37.28,'lng':127.01},preferences={'max_fee_per_hour':0})
        places=[KakaoPlace(kakao_id=str(i),name=str(i),lat=37.28,lng=127.01,distance_m=i) for i in range(3)]
        rows={'0':dict(parking_id=100,fee_per_hour=1), '1':dict(parking_id=101,fee_per_hour=None)}
        async def find(ids):return {k:rows[k] for k in ids if k in rows}
        with patch.object(bp,'search_pk6',AsyncMock(return_value=places)),patch.object(be_backend,'find_parking',find):
            out=await bp.run_be(req,None,37.28,127.01)
        self.assertEqual(out.excluded_counts,{'fee_per_hour_limit':1,'fee_per_hour_missing':1,'db_unregistered':1})
        self.assertEqual(out.count,0)
        self.assertEqual(len(out.excluded),3)

    async def test_page_processing(self):
        import httpx
        pages=[]
        def handler(req):
            page=int(req.url.params['page']);pages.append(page)
            return httpx.Response(200,json={'documents':[{'id':str(page),'place_name':'x','y':'37.28','x':'127.01','distance':'1'}], 'meta':{'is_end':page==2}})
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
            rows=await search_pk6(client,37.28,127.01,600)
        self.assertEqual(pages,[1,2]);self.assertEqual(len(rows),2)

    async def test_rain_parse(self):
        from app.clients.kma import parse_rn1
        self.assertEqual(parse_rn1('30~50mm'),40)
        self.assertIsNone(parse_rn1('50mm 이상'))
        self.assertEqual(parse_rn1('1mm 미만'), 0.5)
        self.assertEqual(parse_rn1('1 mm 미만'), 0.5)
        self.assertIsNone(parse_rn1('2mm 미만'))
        self.assertEqual(parse_rn1('2.5mm'), 2.5)
        self.assertIsNone(parse_rn1('-1'))
        self.assertEqual(parse_rn1('강수없음'),0)

    async def test_weather_slots_and_diagnostics(self):
        rows=[dict(fcstDate='20261106',fcstTime=t,fcstValue=v) for t,v in [('1000','99'),('1100','1'),('1300','3'),('1600','6')]]
        self.assertEqual(forecast_slots(rows,datetime(2026,11,6,10,40,tzinfo=KST)),[1,None,3])
        midnight_rows = [
            {"fcstDate": "20261107", "fcstTime": f"{hour:02d}00", "fcstValue": str(hour)}
            for hour in range(3)
        ]
        self.assertEqual(forecast_slots(midnight_rows, datetime(2026, 11, 6, 23, 55, tzinfo=KST)), [0, 1, 2])
        from evaluate_risk import evaluate_risk
        self.assertEqual(evaluate_risk({'near_river':0},None)['missing_kind'],'all')
        self.assertEqual(evaluate_risk({'near_river':0},dict(current_mm_h=0,forecast_mm_h=[0,None,0,0,0,0]))['missing_kind'],'partial')
        self.assertEqual(evaluate_risk({'near_river':0},dict(current_mm_h=0,forecast_mm_h=[0,None,0]))['missing_kind'],'partial')

    async def test_weather_rows_keeps_warning_on_fetch_failure(self):
        from evaluate_risk import evaluate_risk

        warnings = []
        with (
            patch.object(kma, "_get", AsyncMock(side_effect=kma.KmaError("test"))),
            patch.dict(kma._cache, clear=True),
        ):
            rows, degraded = await bp._weather_rows(
                None, {(60, 121)}, False, warnings, "advisory", {"area": "수원시"},
            )
        self.assertTrue(degraded)
        self.assertTrue(any("기상 자료 누락" in warning for warning in warnings))
        weather = rows[0]["weather"]
        self.assertEqual(weather["forecast_mm_h"], [None, None, None])
        self.assertEqual(evaluate_risk({"near_river": 0}, weather)["reason_code"], "weather_unavailable")
        self.assertEqual(evaluate_risk({"near_river": 1}, weather)["reason_code"], "river_adjacent_warning")
        result = evaluate_risk({"near_river": 0, "facility_type": "underground"}, weather)
        self.assertEqual(result["reason_code"], "underground_warning")

if __name__=='__main__':unittest.main()
