"""
추출된 리포트 데이터를 Notion 페이지로 업로드합니다.

페이지 구조:
  📋 아침 리포트 요약 | YYYY-MM-DD
  ├── Callout: 날짜 + 총 건수
  └── ## 섹터명 (H2)
      └── 종목명 + 제목 (H3)
          ├── 테이블: 증권사·애널리스트·투자의견·목표주가·현재주가·상승여력
          ├── 핵심요약 (단락)
          └── 주요포인트 3개 (불릿)
"""

from collections import defaultdict

import requests

from config import (
    NOTION_API_KEY,
    NOTION_API_VERSION,
    NOTION_BASE_URL,
    NOTION_PARENT_PAGE_ID,
    SECTORS,
)


def _headers() -> dict:
    return {
        "Authorization": f"Bearer {NOTION_API_KEY}",
        "Notion-Version": NOTION_API_VERSION,
        "Content-Type": "application/json",
    }


# ── 블록 헬퍼 ──────────────────────────────────────────────

def _rich(text: str, bold: bool = False, color: str = "default") -> dict:
    return {
        "type": "text",
        "text": {"content": text},
        "annotations": {"bold": bold, "color": color},
    }


def _h2(text: str) -> dict:
    return {"object": "block", "type": "heading_2", "heading_2": {"rich_text": [_rich(text)]}}


def _h3(text: str) -> dict:
    return {"object": "block", "type": "heading_3", "heading_3": {"rich_text": [_rich(text)]}}


def _paragraph(text: str) -> dict:
    return {"object": "block", "type": "paragraph", "paragraph": {"rich_text": [_rich(text)]}}


def _bullet(text: str) -> dict:
    return {
        "object": "block",
        "type": "bulleted_list_item",
        "bulleted_list_item": {"rich_text": [_rich(text)]},
    }


def _callout(text: str, emoji: str = "📊") -> dict:
    return {
        "object": "block",
        "type": "callout",
        "callout": {
            "rich_text": [_rich(text)],
            "icon": {"type": "emoji", "emoji": emoji},
        },
    }


def _divider() -> dict:
    return {"object": "block", "type": "divider", "divider": {}}


def _table_row(cells: list[list[dict]]) -> dict:
    return {
        "object": "block",
        "type": "table_row",
        "table_row": {"cells": cells},
    }


def _table(headers: list[str], rows: list[list[str]]) -> dict:
    """Notion table 블록 (헤더 포함)."""
    col_count = len(headers)

    header_cells = [[_rich(h, bold=True)] for h in headers]
    data_rows = [
        [{"type": "text", "text": {"content": cell}} for cell in row] for row in rows
    ]

    return {
        "object": "block",
        "type": "table",
        "table": {
            "table_width": col_count,
            "has_column_header": True,
            "has_row_header": False,
            "children": [
                _table_row(header_cells),
                *[_table_row(r) for r in data_rows],
            ],
        },
    }


# ── 리포트 → 블록 변환 ──────────────────────────────────────

def _report_blocks(report: dict) -> list[dict]:
    name = report.get("종목명", "—")
    ticker = report.get("티커", "")
    firm = report.get("증권사", "—")
    analyst = report.get("애널리스트", "—")
    opinion = report.get("투자의견", "N.R.")
    tp = report.get("목표주가") or "—"
    cp = report.get("현재주가") or "—"
    upside = report.get("상승여력") or "—"
    tp_change = report.get("목표주가변동") or "—"
    summary = report.get("핵심요약", "")
    points = report.get("주요포인트", [])

    title = f"{name}" + (f" ({ticker})" if ticker else "")
    blocks: list[dict] = [
        _h3(title),
        _table(
            headers=["증권사", "애널리스트", "투자의견", "목표주가", "현재주가", "상승여력", "TP변동"],
            rows=[[firm, analyst, opinion, str(tp), str(cp), str(upside), tp_change]],
        ),
    ]
    if summary:
        blocks.append(_paragraph(summary))
    for point in points[:3]:
        blocks.append(_bullet(point))
    return blocks


def _build_blocks(reports: list[dict], date_str: str) -> list[dict]:
    total = len(reports)
    by_sector: dict[str, list] = defaultdict(list)
    for r in reports:
        by_sector[r.get("섹터", "기타")].append(r)

    blocks: list[dict] = [
        _callout(f"{date_str}  |  총 {total}건", "📰"),
        _divider(),
    ]

    for sector in SECTORS:
        if sector not in by_sector:
            continue
        blocks.append(_h2(f"🔹 {sector}"))
        for report in by_sector[sector]:
            blocks.extend(_report_blocks(report))
            blocks.append(_divider())

    # SECTORS 목록 외 섹터 처리
    for sector, reps in by_sector.items():
        if sector not in SECTORS:
            blocks.append(_h2(f"🔹 {sector}"))
            for report in reps:
                blocks.extend(_report_blocks(report))
                blocks.append(_divider())

    return blocks


# ── Notion API 호출 ─────────────────────────────────────────

def _chunk(lst: list, size: int = 100) -> list[list]:
    """Notion은 한 번에 최대 100개 블록만 허용합니다."""
    return [lst[i : i + size] for i in range(0, len(lst), size)]


def create_page(reports: list[dict], date_str: str) -> str:
    """Notion에 아침 리포트 페이지를 생성하고 URL을 반환합니다."""
    title = f"📰 아침 리포트 요약 | {date_str}"
    all_blocks = _build_blocks(reports, date_str)

    # 첫 번째 요청으로 페이지 + 첫 100개 블록 생성
    first_chunk = all_blocks[:100]
    payload = {
        "parent": {"page_id": NOTION_PARENT_PAGE_ID},
        "icon": {"type": "emoji", "emoji": "📋"},
        "properties": {
            "title": {"title": [{"text": {"content": title}}]}
        },
        "children": first_chunk,
    }

    resp = requests.post(f"{NOTION_BASE_URL}/pages", headers=_headers(), json=payload, timeout=30)
    resp.raise_for_status()
    page = resp.json()
    page_id = page["id"]
    page_url = page.get("url", f"https://notion.so/{page_id.replace('-', '')}")

    # 나머지 블록을 100개씩 append
    for chunk in _chunk(all_blocks[100:], 100):
        body = {"children": chunk}
        r = requests.patch(
            f"{NOTION_BASE_URL}/blocks/{page_id}/children",
            headers=_headers(),
            json=body,
            timeout=30,
        )
        r.raise_for_status()

    return page_url
