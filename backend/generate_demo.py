"""검토한 장소 원본에서 데모 CSV/입력 JSON 생성. 외부 통신 없음."""
import csv
import json
import config
from database import FIELDS


def generate():
    """실제 장소 기반 22개. 미확인 좌표/격자는 NULL, ID는 명시적 데모 별칭."""
    data = config.ROOT / 'data'
    places = json.loads((data/'reviewed_places.json').read_text(encoding='utf-8'))
    profiles = [(0,0,0,0,0),(.1,.2,.3,.4,.45),(.2,.4,.5,.7,1),(.5,.6,.7,.8,1.2),(.4,.1,.3,.2,.6)]
    rows=[]
    for p in places:
        i=p['parking_id']
        row={key:p.get(key) for key in FIELDS}
        aliases=p['verified_kakao_ids']+[f'demo-kakao-{i:03}']
        if i==1: aliases.append('demo-kakao-001-alias')
        row.update(name='[DEMO] '+p['name'],kakao_ids=json.dumps(aliases),capacity=20+i,roof_type='unknown')
        row.update(dict(zip(FIELDS[11:],profiles[(i-1)%5])))
        rows.append(row)
    with (data/'demo_parking.csv').open('w',encoding='utf-8',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=FIELDS);writer.writeheader();writer.writerows(rows)
    grids=sorted({(p['kma_nx'],p['kma_ny']) for p in places if p['kma_nx'] is not None})
    weather=[dict(nx=nx,ny=ny,weather=dict(current_mm_h=75,forecast_mm_h=[60]*6,degraded=False,source='DEMO synthetic')) for nx,ny in grids]
    for name, ids, limits in [('demo_request',range(1,23),{}),('demo_few_neutral',[1,2,3,4,5,6,14],{}),('demo_limits',range(1,23),{'fee_per_hour':1000,'driving_time_min':10,'walking_distance_m':400}),('demo_ties',[3,4,5],{})]:
        payload=dict(current={'lon':127.03,'lat':37.26},destination={'lon':127.015,'lat':37.277},limits=limits,
                     candidates=[dict(kakao_id=f'demo-kakao-{i:03}',driving_time_min=10,walking_distance_m=100 if name=='demo_ties' else i*35) for i in ids],weather_by_grid=json.loads(json.dumps(weather)))
        if name=='demo_request': payload['candidates'].append(dict(kakao_id='demo-kakao-001-alias',driving_time_min=9,walking_distance_m=80))
        if name=='demo_ties':
            for item in payload['weather_by_grid']: item['weather'].update(current_mm_h=0,forecast_mm_h=[0]*6)
        (data/f'{name}.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


if __name__ == '__main__': generate()
