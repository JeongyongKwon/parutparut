"""데모 CSV를 보존하며 현재 ID로 실행 예제만 재생성한다."""
import csv
import json
import config


def generate():
    """확정 CSV → 현재 위치/목적지·경로·기상 모의 JSON. DB와 CSV는 변경하지 않는다."""
    with (config.ROOT/'data/demo_parking.csv').open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    for name, selection, rain, limits in [
        ('demo_request', rows, 0, {'fee_per_hour':3000}),
        ('demo_few_neutral', [r for r in rows if int(r['parking_id']) in (1,3,5)], 60, {}),
        ('demo_limits', rows, 0, {'fee_per_hour':1000,'walking_distance_m':400}),
        ('demo_ties', [r for r in rows if int(r['parking_id']) in (3,4,5)], 0, {})]:
        payload = dict(current={'lon':127.03,'lat':37.26}, destination={'lon':127.015,'lat':37.277},
            limits=limits, candidates=[dict(kakao_id=json.loads(r['kakao_ids'])[0], driving_time_min=10,
            walking_distance_m=100) for r in selection if json.loads(r['kakao_ids'])],
            weather_by_grid=[dict(nx=nx,ny=ny,weather=dict(current_mm_h=rain,forecast_mm_h=[0]*6,
                warning_level='none',degraded=False,source='DEMO synthetic')) for nx,ny in sorted({(int(r['kma_nx']),int(r['kma_ny'])) for r in selection if r['kma_nx'] and r['kma_ny']})])
        (config.ROOT/'data'/f'{name}.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

    base=json.loads((config.ROOT/'data/demo_request.json').read_text(encoding='utf-8'))
    base['limits']={'fee_per_hour':3400}
    for label,rain,warning in [('normal',0,'none'),('30y',60,'none'),('100y',105,'none'),
                              ('200y',120,'none'),('500y',135,'none'),('warning',0,'advisory'),
                              ('missing_weather',None,'none'),('missing_warning',0,'unknown')]:
        payload=json.loads(json.dumps(base))
        for row in payload['weather_by_grid']:
            row['weather'].update(current_mm_h=rain,forecast_mm_h=[0,0,0,None,None,None],warning_level=warning)
        (config.ROOT/'data'/f'v2_{label}.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (config.ROOT/'data/test_3400.json').write_text(json.dumps(base,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


if __name__ == '__main__':
    generate()
