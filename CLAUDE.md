# 아침 리포트 자동 처리 워크플로우

## 트리거

PDF 또는 MD 파일이 `/mnt/user-data/uploads/` 에 업로드되면 **별도 지시 없이** 아래 3단계가 자동 실행됩니다.

## 자동 실행 규칙

파일이 업로드되면 즉시:

```bash
python main.py <업로드된_파일_경로>
```

를 실행하세요.

## Step 1 — PDF/MD 파일 읽기 & 데이터 추출

- `extractor.py`의 `process_files()` 호출
- Claude Sonnet API로 비정형 텍스트 → 구조화 JSON 변환
- 추출 항목: 종목명/티커, 증권사, 애널리스트, 투자의견, 목표주가, 현재주가, 상승여력, 핵심요약(2~3문장), 주요포인트(3개), 섹터

### 섹터 분류 기준

| 섹터 | 키워드 |
|------|--------|
| 방산 | 방위, 방산, 무기, 군수 |
| 2차전지 | 배터리, 전지, 양극재, 음극재 |
| 반도체 | DRAM, NAND, HBM, 파운드리 |
| IT부품·전기전자 | 카메라모듈, PCB, MLCC, 디스플레이 |
| 자동차 | 완성차, 전기차, 하이브리드 |
| 소비재·담배 | 식품, 화장품, 담배, 유통 |
| 바이오 | 제약, 바이오텍, 임상, FDA |
| 통신 | 통신사, 5G, 인터넷 플랫폼 |
| 스페이스 | 위성, 우주, 발사체 |
| 기타 | 위 기준에 해당하지 않는 경우 |

## Step 2 — HTML 위젯 렌더링 (채팅창)

- `renderer.py`의 `render_html()` 호출
- 섹터별 색상 카드 형태로 출력
- 카드 구성: 종목명·증권사·애널리스트 / 투자의견 배지·목표주가·변동여부 / 핵심요약 / 주요포인트 3개

## Step 3 — Notion 페이지 자동 생성

- `notion_uploader.py`의 `create_page()` 호출
- 부모 페이지: `33a4299f7b1d8031b5fcfd560533f79b`
- 제목 형식: `📰 아침 리포트 요약 | YYYY-MM-DD`
- 아이콘: 📋

### Notion 페이지 구조

```
📰 아침 리포트 요약 | YYYY-MM-DD
├── [Callout] 날짜 + 총 건수
└── ## 섹터명 (H2, 섹터별)
    └── 종목명 (H3)
        ├── [Table] 증권사 / 애널리스트 / 투자의견 / 목표주가 / 현재주가 / 상승여력 / TP변동
        ├── [Paragraph] 핵심요약
        └── [Bullet x3] 주요포인트
```

## 환경 변수

`.env` 파일에 설정:

```
ANTHROPIC_API_KEY=sk-ant-...
NOTION_API_KEY=secret_...
```

## 의존성 설치

```bash
pip install -r requirements.txt
```

## 파일 구조

```
moring/
├── main.py              # 오케스트레이터 (진입점)
├── extractor.py         # PDF/MD 읽기 + Claude API 추출
├── renderer.py          # HTML 위젯 생성
├── notion_uploader.py   # Notion API 업로드
├── config.py            # 상수·환경변수 설정
├── requirements.txt
└── .env                 # (gitignore) API 키
```
