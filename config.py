import os
from dotenv import load_dotenv

load_dotenv()

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
NOTION_API_KEY = os.getenv("NOTION_API_KEY", "")

NOTION_PARENT_PAGE_ID = "33a4299f7b1d8031b5fcfd560533f79b"
NOTION_API_VERSION = "2022-06-28"
NOTION_BASE_URL = "https://api.notion.com/v1"

UPLOAD_DIR = "/mnt/user-data/uploads"

SECTORS = [
    "방산",
    "2차전지",
    "반도체",
    "IT부품·전기전자",
    "자동차",
    "소비재·담배",
    "바이오",
    "통신",
    "스페이스",
    "기타",
]

SECTOR_COLORS = {
    "방산":           {"dot": "#dc2626", "bg": "#fef2f2", "border": "#fca5a5"},
    "2차전지":        {"dot": "#2563eb", "bg": "#eff6ff", "border": "#93c5fd"},
    "반도체":         {"dot": "#7c3aed", "bg": "#f5f3ff", "border": "#c4b5fd"},
    "IT부품·전기전자": {"dot": "#0891b2", "bg": "#ecfeff", "border": "#67e8f9"},
    "자동차":         {"dot": "#d97706", "bg": "#fffbeb", "border": "#fcd34d"},
    "소비재·담배":    {"dot": "#16a34a", "bg": "#f0fdf4", "border": "#86efac"},
    "바이오":         {"dot": "#db2777", "bg": "#fdf2f8", "border": "#f9a8d4"},
    "통신":           {"dot": "#0d9488", "bg": "#f0fdfa", "border": "#99f6e4"},
    "스페이스":       {"dot": "#4f46e5", "bg": "#eef2ff", "border": "#a5b4fc"},
    "기타":           {"dot": "#6b7280", "bg": "#f9fafb", "border": "#d1d5db"},
}

OPINION_COLORS = {
    "매수":  {"bg": "#dcfce7", "text": "#166534"},
    "BUY":   {"bg": "#dcfce7", "text": "#166534"},
    "중립":  {"bg": "#fef9c3", "text": "#854d0e"},
    "HOLD":  {"bg": "#fef9c3", "text": "#854d0e"},
    "매도":  {"bg": "#fee2e2", "text": "#991b1b"},
    "SELL":  {"bg": "#fee2e2", "text": "#991b1b"},
    "N.R.":  {"bg": "#f3f4f6", "text": "#374151"},
}
