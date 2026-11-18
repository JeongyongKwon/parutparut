"""호우특보 우선 제외 및 침수지도 포함 여부 판정."""
from validation import number, validate_weather
from risk_rules import YEARS, HOURLY_THRESHOLDS, CUMULATIVE_THRESHOLDS, MAP_YEARS

WARNING_FACILITY_CODES = {
    'underground': 'underground_warning',
    'parking_tower': 'parking_tower_warning',
}


def select_scenario(rainfall, cumulative=False):
    """강수량 mm → 임시 빈도 년. 기준 미만 None."""
    number(rainfall,'rainfall')
    thresholds = CUMULATIVE_THRESHOLDS if cumulative else HOURLY_THRESHOLDS
    return next((year for threshold, year in zip(reversed(thresholds), reversed(YEARS))
                 if rainfall >= threshold), None)


def evaluate_risk(parking, weather):
    """주차장 포함값/특보/현재+3시간 기상 → 제외 여부·복수 사유·지도 적용 근거.

    실제 사용 창은 현재와 미래 3시간. 호우특보 제외는 강수량과 지도 판정보다 우선한다.
    """
    w = weather or {}
    warning = w.get('warning_level','unknown')
    result = dict(status='evaluated',grade=None,excluded=False,reason=None,reason_code=None,
        reason_codes=[],message=None,scenario_years=None,timeline=[],maps={},map_evaluations=[],window_h=3,
        temporary_thresholds=True,warning_level=warning,warning_metadata=w.get('warning_metadata'),
        weather_metadata={k:w.get(k) for k in ('source','degraded','raw_values')},skipped=[])
    def reject(codes, skipped=()):
        result.update(status='excluded',grade='excluded',excluded=True,reason=codes[0],reason_code=codes[0],
                      reason_codes=codes,message='추천 제외: '+', '.join(codes),skipped=list(skipped))
        return result
    near = parking.get('near_river')
    if warning in ('advisory', 'warning'):
        codes = ['river_adjacent_warning'] if near == 1 else []
        facility_code = WARNING_FACILITY_CODES.get(parking.get('facility_type'))
        if facility_code:
            codes.append(facility_code)
        if codes:
            return reject(codes, ['weather', 'maps'])
    if near not in (0,1): return reject(['near_river_unavailable'],['weather','maps'])
    if near and warning not in ('none',): return reject(['warning_unavailable'],['weather','maps'])
    validate_weather(weather)
    forecast = w.get('forecast_mm_h') or [None]*3
    values = [w.get('current_mm_h'), *forecast[:3]]
    if any(v is None for v in values):
        result['missing_kind']='all' if all(v is None for v in values) else 'partial'
        result['weather_metadata']['degraded']=True
        return reject(['weather_unavailable'],['maps'])
    cumulative=0
    for hour,value in enumerate(values):
        if hour: cumulative+=value
        number(cumulative,'cumulative')
        hy=select_scenario(value); cy=select_scenario(cumulative,True) if hour else None
        result['timeline'].append(dict(hour=hour,hourly_mm=value,cumulative_mm=cumulative if hour else None,
            hourly_scenario=hy,cumulative_scenario=cy,scenario_years=max(hy or 0,cy or 0) or None))
    selected=max(r['scenario_years'] or 0 for r in result['timeline']) or None
    result['scenario_years']=selected
    codes=[]
    # 원자료가 빈도에 따라 완전히 중첩된다는 보장은 없다.
    # 최고 빈도만 확인하면 앞 시간의 침수 또는 결측을 놓치므로 모든 시점의
    # 선택 빈도를 검사한다. maps는 기존 계약대로 최고 빈도 요약을 유지한다.
    scenarios=sorted({r['scenario_years'] for r in result['timeline'] if r['scenario_years']})
    result['map_evaluations']=[]
    for kind,years in MAP_YEARS.items():
        year=max((y for y in years if selected and y<=selected),default=None)
        value=parking.get(f'{kind}_flood_{year}y') if year else None
        result['maps'][kind]=dict(scenario_years=year,included=value,status='not_applicable' if year is None else 'missing' if value is None else 'checked')
        checked_years=sorted({max((y for y in years if y<=scenario),default=0) for scenario in scenarios}-{0})
        for checked_year in checked_years:
            included=parking.get(f'{kind}_flood_{checked_year}y')
            if included not in (0,1,None): raise ValueError('지도 포함값은 0/1/None')
            result['map_evaluations'].append(dict(kind=kind,scenario_years=checked_year,included=included))
            if included==1 and kind+'_flood_map' not in codes: codes.append(kind+'_flood_map')
            if included is None and 'flood_map_unavailable' not in codes: codes.append('flood_map_unavailable')
    if codes:return reject(codes)
    result.update(grade='neutral',reason='below_threshold' if selected is None else 'no_exclusion',
                  message='이번 규칙의 제외 조건에 해당하지 않음')
    return result
