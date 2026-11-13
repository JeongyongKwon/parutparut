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
from app.clients import be_backend
from database import get_parking_details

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
        rows=await repo.list_all(100,0)
        self.assertEqual(len(rows),80)
        self.assertNotIn(2,[r.parking_id for r in rows])
        self.assertEqual(len(await repo.get_by_kakao_ids(['834448147','18579189'])),1)
        self.assertEqual(await repo.get_many([2,999]),[])
        self.assertEqual(await repo.get_many([]),[])
        from app.api.parkings import get_parking, list_parkings
        detail=await get_parking(5,repo)
        self.assertNotIn('flood_depth_30y_m',detail.model_dump())
        self.assertNotIn('max_flood_depth_m',detail.model_dump())
        self.assertEqual(detail.urban_flood_30y,0)
        self.assertEqual(await repo.get_flood_records([5]),{5:[]})
        self.assertEqual(len(await list_parkings('5,5',100,0,repo)),1)
        from fastapi import HTTPException
        with self.assertRaises(HTTPException): await get_parking(2,repo)
        with (ROOT/'data/demo_parking.csv').open(encoding='utf-8-sig') as f:
            for raw,row in zip(csv.DictReader(f),rows):
                for key,value in row.model_dump().items():
                    if key=='kakao_id':continue
                    if value is None:
                        self.assertEqual(raw[key],'NULL');continue
                    expected=raw[key]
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
            good=len(c)>=20
            return dict(needs_more_candidates=not good,status='insufficient',recommendations=[],excluded=[])
        with patch.object(bp,'search_pk6',search),patch.object(be_backend,'find_parking',find),patch.object(be_backend,'score',score),patch.object(bp,'fetch_many',routes),patch.object(bp,'_weather_rows',AsyncMock(return_value=([],False))):
            out=await bp.run_be(req,None,37.28,127.01,RuntimeError)
        self.assertEqual([len(b) for b in batches],[10,10])
        self.assertEqual(calls,[600])
        self.assertEqual(out.excluded_counts,{'same_parking_alias':1,'db_unregistered':1})
        self.assertEqual(len(out.excluded),sum(out.excluded_counts.values()))

    async def test_empty_expansion_failure(self):
        req=RecommendRequest(origin={'lat':37.26,'lng':127.03},destination={'lat':37.28,'lng':127.01},preferences={'max_walk_m':50})
        calls=[]
        async def search(*a):calls.append(a[-1]);return []
        with patch.object(bp,'search_pk6',search):out=await bp.run_be(req,None,37.28,127.01,RuntimeError)
        self.assertEqual(calls,list(range(600,2001,200)))
        self.assertEqual((out.status,out.count,out.shortfall,out.needs_more_candidates),('insufficient',0,5,False))
        with patch.object(bp,'search_pk6',AsyncMock(side_effect=KakaoError('test'))):out=await bp.run_be(req,None,37.28,127.01,RuntimeError)
        self.assertEqual(out.termination_reason,'search_failed')

    async def test_real_scoring_warning_and_three_stop(self):
        req=RecommendRequest(origin={'lat':37.26,'lng':127.03},destination={'lat':37.28,'lng':127.01})
        data=get_parking_details([1,3,5],ROOT/'data/DB_demo.db')
        places=[KakaoPlace(kakao_id=r['kakao_ids'][0],name=r['name'],lat=r['latitude'],lng=r['longitude'],distance_m=i) for i,r in enumerate(data)]
        async def routes(client,o,d,lots):return {l.parking_id:route.RouteResult(10,100) for l in lots},[]
        async def weather(client, grids, simulate, warnings, warning_level, warning_metadata):
            return [dict(nx=x, ny=y, weather=dict(current_mm_h=0, forecast_mm_h=[0]*6,
                         warning_level=warning_level, warning_metadata=warning_metadata)) for x, y in grids], False
        with patch.object(bp,'search_pk6',AsyncMock(return_value=places)),patch.object(bp,'fetch_many',routes),patch.object(bp,'_weather_rows',weather):
            out=await bp.run_be(req,None,37.28,127.01,RuntimeError)
        self.assertEqual(out.count,3)
        self.assertFalse(out.needs_more_candidates)
        self.assertEqual(out.status,'insufficient')
        self.assertTrue(all(not r.risk['excluded'] for r in out.recommendations))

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
            out=await bp.run_be(req,None,37.28,127.01,RuntimeError)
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

    async def test_spatial_boundary_and_crs(self):
        from spatial_input import map_membership
        box={'type':'Polygon','coordinates':[[[126,36],[128,36],[128,38],[126,38],[126,36]]]}
        flood={'type':'Polygon','coordinates':[[[127,37],[128,37],[128,38],[127,38],[127,37]]]}
        args=dict(source_crs='EPSG:4326',coverage_geometry=box,flood_geometries=[flood])
        self.assertEqual(map_membership(127,37,**args),1)
        self.assertEqual(map_membership(126.5,36.5,**args),0)
        self.assertIsNone(map_membership(125,35,**args))
        args['flood_geometries']=None
        self.assertIsNone(map_membership(127,37,**args))
        from shapely.geometry import shape,mapping
        from shapely.ops import transform
        from pyproj import Transformer
        tr=Transformer.from_crs(4326,3857,always_xy=True).transform
        self.assertEqual(map_membership(127.5,37.5,source_crs='EPSG:3857',
            coverage_geometry=mapping(transform(tr,shape(box))),
            flood_geometries=[mapping(transform(tr,shape(flood)))]),1)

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
        self.assertEqual(forecast_slots(rows,datetime(2026,11,6,10,40,tzinfo=KST)),[1,None,3,None,None,6])
        from evaluate_risk import evaluate_risk
        self.assertEqual(evaluate_risk({'near_river':0},None)['missing_kind'],'all')
        self.assertEqual(evaluate_risk({'near_river':0},dict(current_mm_h=0,forecast_mm_h=[0,None,0,0,0,0]))['missing_kind'],'partial')

if __name__=='__main__':unittest.main()
