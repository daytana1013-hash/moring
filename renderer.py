"""
추출된 리포트 데이터를 섹터별 HTML 위젯으로 렌더링합니다.
"""

from collections import defaultdict
from config import SECTOR_COLORS, OPINION_COLORS, SECTORS


def _opinion_badge(opinion: str) -> str:
    colors = OPINION_COLORS.get(opinion, OPINION_COLORS["N.R."])
    return (
        f'<span style="background:{colors["bg"]};color:{colors["text"]};'
        f'padding:2px 8px;border-radius:9999px;font-size:12px;font-weight:600;">'
        f"{opinion}</span>"
    )


def _tp_change_badge(change: str | None) -> str:
    if not change:
        return ""
    icons = {"상향": ("▲", "#16a34a"), "하향": ("▼", "#dc2626"), "유지": ("→", "#6b7280")}
    icon, color = icons.get(change, ("", "#6b7280"))
    return (
        f' <span style="color:{color};font-size:11px;font-weight:600;">{icon} TP {change}</span>'
    )


def _upside_text(upside: str | None) -> str:
    if not upside:
        return ""
    color = "#16a34a" if upside.startswith("+") else "#dc2626"
    return f' <span style="color:{color};font-size:12px;font-weight:500;">({upside})</span>'


def _card(report: dict) -> str:
    sector = report.get("섹터", "기타")
    colors = SECTOR_COLORS.get(sector, SECTOR_COLORS["기타"])

    name = report.get("종목명", "—")
    ticker = report.get("티커")
    firm = report.get("증권사", "—")
    analyst = report.get("애널리스트", "")
    opinion = report.get("투자의견", "N.R.")
    tp = report.get("목표주가")
    cp = report.get("현재주가")
    upside = report.get("상승여력")
    tp_change = report.get("목표주가변동")
    summary = report.get("핵심요약", "")
    points = report.get("주요포인트", [])
    source = report.get("_source_file", "")

    ticker_str = f" <span style='color:#6b7280;font-size:13px;'>({ticker})</span>" if ticker else ""
    analyst_str = f" · {analyst}" if analyst else ""
    tp_str = f"{int(tp):,}" if tp and str(tp).isdigit() else (tp or "—")
    cp_str = f"{int(cp):,}" if cp and str(cp).isdigit() else (cp or "—")

    points_html = "".join(
        f'<li style="margin:4px 0;color:#374151;">{p}</li>' for p in points[:3]
    )

    return f"""
<div style="
  background:{colors['bg']};
  border:1px solid {colors['border']};
  border-radius:10px;
  padding:14px 16px;
  margin-bottom:10px;
">
  <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:8px;">
    <div>
      <span style="font-size:15px;font-weight:700;color:#111827;">{name}</span>{ticker_str}
      <div style="color:#6b7280;font-size:12px;margin-top:2px;">{firm}{analyst_str}</div>
    </div>
    <div style="text-align:right;flex-shrink:0;">
      {_opinion_badge(opinion)}{_tp_change_badge(tp_change)}
      <div style="font-size:12px;color:#374151;margin-top:4px;">
        TP <strong>{tp_str}</strong>{_upside_text(upside)}
      </div>
      <div style="font-size:11px;color:#9ca3af;">현재가 {cp_str}</div>
    </div>
  </div>
  <div style="margin-top:10px;font-size:13px;color:#1f2937;line-height:1.6;">{summary}</div>
  {"<ul style='margin:8px 0 0 16px;padding:0;font-size:13px;'>" + points_html + "</ul>" if points else ""}
  {"<div style='margin-top:6px;font-size:10px;color:#d1d5db;'>📄 " + source + "</div>" if source else ""}
</div>"""


def _sector_block(sector: str, reports: list[dict]) -> str:
    colors = SECTOR_COLORS.get(sector, SECTOR_COLORS["기타"])
    cards = "".join(_card(r) for r in reports)
    count = len(reports)
    return f"""
<div style="margin-bottom:24px;">
  <div style="display:flex;align-items:center;gap:8px;margin-bottom:12px;">
    <span style="width:10px;height:10px;border-radius:50%;background:{colors['dot']};display:inline-block;"></span>
    <span style="font-size:16px;font-weight:700;color:#111827;">{sector}</span>
    <span style="background:#e5e7eb;color:#6b7280;font-size:11px;padding:1px 7px;border-radius:9999px;">{count}건</span>
  </div>
  {cards}
</div>"""


def render_html(reports: list[dict], date_str: str) -> str:
    """섹터별로 그룹화된 전체 HTML 위젯을 생성합니다."""
    by_sector: dict[str, list] = defaultdict(list)
    for r in reports:
        sector = r.get("섹터", "기타")
        by_sector[sector].append(r)

    sector_blocks = ""
    for sector in SECTORS:
        if sector in by_sector:
            sector_blocks += _sector_block(sector, by_sector[sector])
    # SECTORS 목록에 없는 섹터가 있으면 마지막에 추가
    for sector, reps in by_sector.items():
        if sector not in SECTORS:
            sector_blocks += _sector_block(sector, reps)

    total = len(reports)
    return f"""<div style="font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;max-width:720px;margin:0 auto;">
  <div style="background:#1e293b;color:#f8fafc;border-radius:12px;padding:16px 20px;margin-bottom:20px;">
    <div style="font-size:18px;font-weight:700;">📰 아침 리포트 요약</div>
    <div style="font-size:13px;color:#94a3b8;margin-top:4px;">{date_str} · 총 {total}건</div>
  </div>
  {sector_blocks}
</div>"""
