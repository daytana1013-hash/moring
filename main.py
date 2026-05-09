"""
아침 리포트 자동 처리 오케스트레이터.

실행 방법:
  python main.py                          # UPLOAD_DIR 의 모든 파일 처리
  python main.py report1.pdf report2.pdf  # 특정 파일만 처리

트리거 (Claude Code 채팅):
  PDF 또는 MD 파일이 업로드되면 이 스크립트가 자동으로 실행됩니다.
"""

import sys
from datetime import date

from extractor import discover_uploads, process_files
from notion_uploader import create_page
from renderer import render_html


def run(paths: list[str]) -> None:
    if not paths:
        print("처리할 파일이 없습니다.")
        return

    today = date.today().strftime("%Y-%m-%d")
    print(f"\n{'='*50}")
    print(f"📰 아침 리포트 처리 시작 | {today}")
    print(f"{'='*50}")
    print(f"대상 파일: {len(paths)}개\n")

    # Step 1: 데이터 추출
    reports = process_files(paths)
    if not reports:
        print("추출된 리포트가 없습니다.")
        return

    print(f"\n총 {len(reports)}개 리포트 추출 완료.\n")

    # Step 2: HTML 위젯 출력 (채팅창 렌더링용)
    html = render_html(reports, today)
    print("── HTML 위젯 ──")
    print(html)
    print()

    # Step 3: Notion 페이지 생성
    try:
        url = create_page(reports, today)
        print(f"✅ Notion 페이지 생성 완료: {url}")
    except Exception as e:
        print(f"⚠️  Notion 업로드 실패: {e}")


def main() -> None:
    if len(sys.argv) > 1:
        # 명령행 인자로 파일 경로를 받은 경우
        paths = sys.argv[1:]
    else:
        # UPLOAD_DIR에서 자동 탐색
        from extractor import discover_uploads
        paths = discover_uploads()
        if not paths:
            print(f"업로드 디렉토리에 처리할 파일이 없습니다.")
            return

    run(paths)


if __name__ == "__main__":
    main()
