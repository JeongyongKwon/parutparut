"""2026-11-13 조사 결과 적용. 기존 지도/좌표/요금 등은 그대로 보존한다."""
import csv
import io
import json
import sqlite3
from pathlib import Path
from contextlib import closing
from database import FIELDS
from migrate_v4 import migrate
from risk_rules import FACILITY_LABELS

ROOT = Path(__file__).resolve().parent
PORTAL = 'https://parking.suwonudc.co.kr/'
CAPACITY = {3:163,4:63,5:65,6:243,7:87,8:119,9:175,10:153,11:136,12:80,13:56,22:77,23:51,25:92,26:271,27:204,28:69,29:100,30:748,31:66,32:129,33:136,34:244,35:258}
MUSEUM = 'https://suma.suwon.go.kr/views/come.do'
CENTER = 'https://www.suwonudc.co.kr/park/PageLink.do?link=forward%3A%2FPageContent.do&menuNo=080000&subMenuNo=080100&thirdMenuNo=080101'
SOURCES = {
3:('outdoor_open','https://news.suwon.go.kr/_Ext/news/viewPrint.php?reqIdx=201810300123291754','2018 현장 기사: 지상 1층, 우천 시 이용 불편. 이후 구조 변경 여부는 현장 재확인 필요.'),
6:('underground','https://www.suwon.go.kr/webcontent/ckeditor/2019/5/15/7da19c24-22c3-455a-9994-fa153aab9505.pdf','공영주차장 현황: 교동98, 지하2~지상5층.'),
7:('underground','https://paldal.suwon.go.kr/submain_view.asp?menuid=sub031801','민방위 대피시설: 창룡공영 주차장 지하1층, 월드컵로381번길2.'),
8:('underground','https://paldal.suwon.go.kr/submain_view.asp?menuid=sub031801','민방위 대피시설: 우만동공영 주차장 지하1층, 세지로436.'),
22:('underground',MUSEUM,'미술관 공식 안내: 지하주차장 77면.'),
28:('underground','https://news.suwon.go.kr/_Ext/news/viewPrint.php?reqIdx=202601141429165746','2026 현장 기사: 지상32면, 지하36면. 혼합시설은 지하로 통합. 수용 대수는 최신 운영 포털69면 우선.'),
30:('underground','https://council.suwon.go.kr/viewer/minutes.do?uid=14190','시의회 회의록: 농수산물시장 전기차 충전구역 지하5면/지상5면. 지하 주차공간 확인.'),
31:('underground','https://ksun.suwon.go.kr/excel/parking.asp?MenuID=sub040302&TopID=sub04','권선동980: 지상 어린이공원, 지하주차장66면.'),
32:('underground',CENTER,'운영기관 층별 안내: 1층 및 지하1층 환승주차장. 혼합시설은 지하로 통합.')}
NOTES = {
1:'화성행궁 명칭/주소와 기존 대표 좌표의 시설 동일성 미확인. 공식 자료도181/212면 상이하여 적용 보류.',
5:'과거 도서관 안내73면보다 현 운영 포털65면 우선.',
9:'준공 보도173면보다 현 운영 포털175면 우선. 지상3층4단(옥상 포함) 확인, 옥상 지붕/지하 포함 여부 미확인으로 유형 보류.',
10:'준공 보도159면보다 현 운영 포털153면 우선. 보도 주소 동말로73-2와 기존 주소 차이 기록. 옥상 포함 건물이나 전체 구조 미확인으로 유형 보류.',
23:'권선동1189 터미널공영51면. 별도 고가하부 터미널 주차장과 구분.',
24:'DB 주소 고색동551과 운영기관 수원화물차고지 고색동1196의 동일성 미확인. 포털209면 적용 보류.',
26:'시공사 지상3층/250면 자료와 현 운영 포털271면 차이. 최신 총면수 우선, 전체 주차구역 구성 미확인.',
27:'준공 보도4층 주차전용건물206면과 현 포털204면 차이. 최신 총면수 우선, 옥상/지하 주차구역 구성 미확인.',
30:'과거545/787면 대신 현 운영 포털748면 사용.',
32:'수용 대수129면은 운영기관 환승주차장 현황 사용. 층별 구조는 환승센터 안내 참조.',
33:'세류역환승136면. 안내자료 간 장지동 지번 차이가 있어 출입구 좌표는 별도 재확인 필요.',
35:'구청 안내250면과 현 운영 포털258면 상이. 운영 포털 우선. 지상이라는 설명만으로 노천/지붕을 단정하지 않음.'}

def main():
    source=ROOT/'data/demo_parking.csv'
    rows=list(csv.DictReader(source.open(encoding='utf-8-sig',newline='')))
    db=ROOT/'data/DB_demo.db'
    with closing(sqlite3.connect(db)) as c:
        c.row_factory=sqlite3.Row
        before=[dict(r) for r in c.execute('SELECT * FROM parking ORDER BY parking_id')]
    entries=[]
    for row in rows:
        pid=int(row['parking_id']); cap=CAPACITY.get(pid)
        facility,url,detail=SOURCES.get(pid,('unknown',None,'명칭·주소로 조사했으나 전체 주차구역의 지하/건물/야외/지붕 구성을 확인할 근거 부족.'))
        capurl=MUSEUM if pid==22 else ('https://www.suwonudc.co.kr/park/PageLink.do?link=forward%3A%2FPageContent.do&menuNo=010000&subMenuNo=010600&thirdMenuNo=010602' if pid==32 else PORTAL)
        entries.append(dict(parking_id=pid,name=row['name'],address=row['address'],capacity=cap,facility_type=facility,capacity_sources=[capurl] if cap is not None else [],facility_sources=[url] if url else [],facility_basis=detail,notes=NOTES.get(pid,'총 주차면수 확인. 현재 잔여면수와 구분.' if cap is not None else '동일 시설 전체 수용 대수를 확인할 신뢰할 만한 공개 근거를 찾지 못함. 임의 값 제거.')))
        row.pop('roof_type',None);row['capacity']='' if cap is None else str(cap);row['facility_type']=facility
    assert len(rows)==34 and len({r['parking_id'] for r in rows})==34
    migrate(db)
    with closing(sqlite3.connect(db)) as c,c:
        c.executemany('UPDATE parking SET capacity=?,facility_type=? WHERE parking_id=?',[(e['capacity'],e['facility_type'],e['parking_id']) for e in entries])
        c.row_factory=sqlite3.Row
        after=[dict(r) for r in c.execute('SELECT * FROM parking ORDER BY parking_id')]
        retained=lambda r:{k:v for k,v in r.items() if k not in ('capacity','facility_type','roof_type')}
        assert [retained(r) for r in before]==[retained(r) for r in after]
    out=io.StringIO(newline='');w=csv.DictWriter(out,fieldnames=FIELDS);w.writeheader();w.writerows(rows)
    for p in (source,ROOT/'api/data/demo_parking_filled.csv'):p.write_bytes(out.getvalue().encode('utf-8'))
    template=ROOT/'data/parking_template.csv'
    old=list(csv.DictReader(template.open(encoding='utf-8-sig',newline='')))
    with template.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=FIELDS);w.writeheader()
        for r in old:
            r={k:r.get(k,'') for k in FIELDS};r['capacity']='';r['facility_type']='unknown';w.writerow(r)
    evidencepath=ROOT/'data/v2_field_evidence.json'
    evidence=[e for e in json.loads(evidencepath.read_text(encoding='utf-8')) if e['field'] not in ('capacity','facility_type','roof_type')]
    for e in entries:
        for field in ('capacity','facility_type'):
            urls=e[field+'_sources' if field=='capacity' else 'facility_sources']
            evidence.append(dict(parking_id=e['parking_id'],field=field,value=e[field],basis='public_source_review' if urls else 'unconfirmed',source=urls or None,reviewed_at='2026-11-13'))
    evidencepath.write_text(json.dumps(evidence,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (ROOT/'data/facility_capacity_review.json').write_text(json.dumps(dict(reviewed_at='2026-11-13',parkings=entries),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    lines=['# 수용 대수·시설 유형 재조사 (2026-11-13)','', '현재 DB 34곳 전수 검색. 공개자료 기반이며 현장 실측값이 아닙니다. 확인하지 못한 값은 unknown입니다.', '', '혼합 유형: 지하 우선, 야외+건물은 야외. 지붕 야외+건물은 지붕 야외. 개방된 옥상 주차공간은 야외에 포함하며, 지붕 여부를 확인하지 못하면 추정하지 않습니다.', '', 'capacity 미확인: 보고서 unknown, CSV 빈칸, DB NULL, API null. facility_type 미확인: 문자열 unknown. roof_type은 제거했습니다. 수용 대수는 전체 시설 기준이며 특정 층의 대수가 아닙니다.', '', '| ID | 주차장 | capacity | 시설 유형 | 확인 내용 |','|---|---|---:|---|---|']
    for e in entries:lines.append(f"| {e['parking_id']} | {e['name'].replace('[DEMO] ','')} | {e['capacity'] if e['capacity'] is not None else 'unknown'} | {FACILITY_LABELS[e['facility_type']]} | {e['notes']} {e['facility_basis']} |")
    lines+=['','## 출처','', '조회일은 조사일이며 자료 작성일과 다릅니다. 오래된 구조 자료는 현장 변경 가능성이 있습니다. 공식 운영 포털의 총면수를 과거 준공 당시 면수보다 우선했습니다.']
    for e in entries:
        urls=list(dict.fromkeys(e['capacity_sources']+e['facility_sources']))
        if urls:lines.append(f"- {e['parking_id']}번: "+' · '.join(f'[출처{i+1}]({u})' for i,u in enumerate(urls)))
    (ROOT/'data/FACILITY_REVIEW.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps(dict(total=len(entries),capacity_confirmed=len(CAPACITY),facility_confirmed=len(SOURCES)),ensure_ascii=False))

if __name__=='__main__':main()
