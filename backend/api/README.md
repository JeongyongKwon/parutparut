> 2026-11-06 갱신 안내: 아래는 이전 조사/연동 기록을 포함합니다. 현재 기준은 backend/README.md와 TEAM_HANDOFF.md입니다. demo_parking.csv는 연무대를 제외한 21곳이며 실제 ID가 반영됐습니다. reviewed_places.json은 생성 원본이 아닙니다. 구형 sample.db와 임시 추천 분기는 팀원 정리 대상입니다.

# 파릇파릇 API (FastAPI)

## 실행 방법 (Windows PowerShell)

```
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env      # 그 다음 .env 를 열어 KAKAO_REST_API_KEY 입력
uvicorn app.main:app --reload
```

- 상태 확인: http://localhost:8000/health
- API 문서(Swagger): http://localhost:8000/docs

## 폴더 구조

```
app/
  main.py        FastAPI 앱, CORS, /health
  core/config.py 환경변수 설정
  api/           엔드포인트
  clients/       카카오·기상청 등 외부 API 호출
  pipeline/      추천 파이프라인 (1~6단계)
  repo/          DB 접근 (SQLite)
data/            개발용 샘플 DB
scripts/         데이터 변환 스크립트
```

## 주의

- `.env` 는 Git에 올리지 않는다. 키는 채팅·코드에 붙여넣지 않는다.
