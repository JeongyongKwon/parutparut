"""고정 데모 원본 CSV/JSON 재생성. 실제 DB/자료는 읽거나 쓰지 않는다."""
import csv
import json
import config
from database import FIELDS


def generate():
    """가상 30개와 입력 사례 4개를 생성한다. 실제 경기/기상/카카오 자료가 아니다."""
    data = config.ROOT / "data"
    data.mkdir(exist_ok=True)
    with (data / "demo_parking.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(FIELDS)
        profiles = [(0,0,0,0,0), (.1,.2,.3,.4,.45), (.2,.4,.5,.7,1), (.5,.6,.7,.8,1.2), (.4,.1,.3,.2,.6)]
        for i in range(1,31):
            row, col = divmod(i-1,6)
            writer.writerow([i, f"demo-kakao-{i:03}", f"[DEMO] 가상 팔달 주차장 {i:02}", "[DEMO] 가상 주소",
                round(37.263+row*.0035,6), round(127.003+col*.0046,6), 1000 if i <= 3 else (i%8)*500,
                20+i, ["ground","underground","mixed","unknown"][i%4], 60, 121 if i <= 24 else 122,
                *profiles[(i-1)%5]])
    payload = dict(current={"lon":127.03,"lat":37.26}, destination={"lon":127.015,"lat":37.277}, limits={},
        candidates=[dict(kakao_id=f"demo-kakao-{i:03}", driving_time_min=10 if i <= 3 else i/2,
                         walking_distance_m=100 if i <= 3 else i*35) for i in range(1,31)],
        weather_by_grid=[dict(nx=60,ny=121,weather=dict(current_mm_h=75,forecast_mm_h=[60]*6,recent_cum_mm=None,window_h=None,degraded=False,source="DEMO synthetic")),
                         dict(nx=60,ny=122,weather=dict(current_mm_h=None,forecast_mm_h=[0]*6,degraded=True,source="DEMO missing"))])
    for name, selection, limits in [("demo_request",None,{}), ("demo_few_neutral",[1,2,3,4,5,6,27],{}),
                                    ("demo_limits",None,{"fee_per_hour":1000,"driving_time_min":10,"walking_distance_m":400}),
                                    ("demo_ties",[1,2,3],{})]:
        request = json.loads(json.dumps(payload))
        request["limits"] = limits
        if selection:
            request["candidates"] = [row for row in request["candidates"] if int(row["kakao_id"][-3:]) in selection]
        if name == "demo_ties":
            request["weather_by_grid"][0]["weather"].update(current_mm_h=0,forecast_mm_h=[0]*6)
        (data / f"{name}.json").write_text(json.dumps(request,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")


if __name__ == "__main__":
    generate()
