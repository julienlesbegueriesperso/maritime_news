import sys
from pathlib import Path

if getattr(sys, 'frozen', False):
    BASE_DIR = Path(sys.executable).parent
else:
    BASE_DIR = Path(__file__).parent

OUTPUT_DIR = BASE_DIR / "maritime_news"
OUTPUT_DIR.mkdir(exist_ok=True)

SCRAPER_URLS = {
    "maritimeprofessional": "https://www.maritimeprofessional.com/",
    "gcaptain": "https://gcaptain.com/",
    "tradewinds": "https://www.tradewindsnews.com/",
    "splash247": "https://splash247.com/",
    "maritimeexecutive": "https://www.maritime-executive.com/",
}

SCHEDULE_HOUR = 8
SCHEDULE_MINUTE = 0

OLLAMA_BASE_URL = "http://localhost:11434/v1"
OLLAMA_MODEL = "lfm2:latest"  # "lfm2.5-thinking"

WEBSEARCH_QUERIES = [
    "maritime shipping news today",
    "port news shipping industry",
    "container shipping market",
    "oil tankers VLCC",
    "maritime regulations 2026",
]
