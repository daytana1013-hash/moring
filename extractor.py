"""
PDF/MD 파일에서 증권 리포트 데이터를 추출합니다.
Claude API를 사용해 비정형 텍스트에서 구조화된 데이터를 뽑아냅니다.
"""

import json
import os
from pathlib import Path

import anthropic
import pdfplumber

from config import ANTHROPIC_API_KEY, SECTORS, UPLOAD_DIR

client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

EXTRACTION_PROMPT = """
다음은 증권사 아침 리포트 텍스트입니다. 아래 JSON 형식으로 정확히 추출해주세요.

섹터 분류 기준:
- 방산: 방위산업, 방산, 무기, 군수 관련
- 2차전지: 배터리, 전지, LFP, NCA, 양극재, 음극재, 전해질, 분리막
- 반도체: 메모리, 비메모리, DRAM, NAND, HBM, 파운드리, 팹리스
- IT부품·전기전자: 카메라모듈, PCB, MLCC, 디스플레이, 전장부품, 스마트폰 부품
- 자동차: 완성차, 자동차 부품, 전기차, 하이브리드
- 소비재·담배: 식품, 의류, 화장품, 담배, 유통, 리테일
- 바이오: 제약, 바이오텍, 의료기기, 임상, FDA
- 통신: 통신사, 5G, 인터넷, 플랫폼
- 스페이스: 위성, 우주, 발사체, 항공
- 기타: 위 어디에도 해당하지 않는 경우

추출 규칙:
- 목표주가는 숫자만 (예: "45,000" → "45000", "없음"이면 null)
- 현재주가는 숫자만 (없으면 null)
- 상승여력은 % 포함 문자열 (예: "+23.5%", 없으면 null)
- 투자의견은 "매수", "중립", "매도", "N.R." 중 하나 (영문이면 한국어로 변환, 없으면 "N.R.")
- 목표주가 변동: 이전 대비 변경 여부 ("상향", "하향", "유지", null)
- 핵심 요약은 투자 thesis 중심으로 2~3문장
- 주요 포인트는 실적·밸류에이션·모멘텀 중심으로 3개

반드시 유효한 JSON만 출력하고 다른 텍스트는 포함하지 마세요.

{
  "종목명": "string",
  "티커": "string or null",
  "증권사": "string",
  "애널리스트": "string or null",
  "투자의견": "매수 | 중립 | 매도 | N.R.",
  "목표주가": "string or null",
  "현재주가": "string or null",
  "상승여력": "string or null",
  "목표주가변동": "상향 | 하향 | 유지 | null",
  "핵심요약": "string",
  "주요포인트": ["string", "string", "string"],
  "섹터": "방산 | 2차전지 | 반도체 | IT부품·전기전자 | 자동차 | 소비재·담배 | 바이오 | 통신 | 스페이스 | 기타"
}

리포트 텍스트:
"""


def read_pdf(path: str) -> str:
    """pdfplumber로 PDF 텍스트를 추출합니다."""
    text_parts = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages[:10]:  # 최대 10페이지
            text = page.extract_text()
            if text:
                text_parts.append(text)
    return "\n".join(text_parts)


def read_md(path: str) -> str:
    with open(path, encoding="utf-8") as f:
        return f.read()


def extract_report_data(text: str, filename: str = "") -> dict:
    """Claude API로 리포트 텍스트에서 구조화된 데이터를 추출합니다."""
    prompt = EXTRACTION_PROMPT + text[:8000]  # 토큰 절약을 위해 8000자 제한

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}],
    )

    raw = response.content[0].text.strip()

    # JSON 블록 펜스가 있으면 제거
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
        raw = raw.strip()

    data = json.loads(raw)

    # 파일명을 fallback으로 사용
    if not data.get("종목명") and filename:
        data["종목명"] = Path(filename).stem

    # 섹터 검증
    if data.get("섹터") not in SECTORS:
        data["섹터"] = "기타"

    data["_source_file"] = os.path.basename(filename)
    return data


def load_file(path: str) -> str:
    """경로에 따라 PDF 또는 MD 파일을 읽습니다."""
    ext = Path(path).suffix.lower()
    if ext == ".pdf":
        return read_pdf(path)
    elif ext in (".md", ".txt"):
        return read_md(path)
    else:
        raise ValueError(f"지원하지 않는 파일 형식: {ext}")


def process_files(paths: list[str]) -> list[dict]:
    """여러 파일을 순서대로 처리하고 추출 결과 리스트를 반환합니다."""
    results = []
    for path in paths:
        try:
            text = load_file(path)
            data = extract_report_data(text, filename=path)
            results.append(data)
            print(f"[OK] {os.path.basename(path)} → {data.get('종목명')} ({data.get('섹터')})")
        except Exception as e:
            print(f"[ERR] {os.path.basename(path)}: {e}")
    return results


def discover_uploads() -> list[str]:
    """UPLOAD_DIR에서 처리 대상 파일 목록을 반환합니다."""
    upload_path = Path(UPLOAD_DIR)
    if not upload_path.exists():
        return []
    supported = (".pdf", ".md", ".txt")
    return sorted(str(p) for p in upload_path.iterdir() if p.suffix.lower() in supported)
