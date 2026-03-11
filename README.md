# Maritime News Reporter

Automated daily maritime news scraper that generates PDF reports with AI-analyzed high-impact stories.

## Features

- Scrapes 5 maritime news websites: Maritime Professional, gCaptain, TradeWinds, Splash247, Maritime Executive
- DuckDuckGo web search for maritime-related queries
- AI-powered analysis using local LLM (Ollama)
- Generates professional PDF reports with:
  - Executive summary
  - Sources overview table
  - Key highlights
  - Top stories with impact levels
  - Network diagram (Mermaid)
  - Market outlook
- Scheduled daily execution or on-demand

## Installation

```bash
# Activate virtual environment
source .venv/bin/activate

# Install dependencies
pip install -e .
```

## Configuration

Edit `config.py` to customize:
- `SCHEDULE_HOUR` / `SCHEDULE_MINUTE` - Daily run time (default: 8:00)
- `OLLAMA_MODEL` - LLM model name (default: lfm2.5-thinking)
- `OLLAMA_BASE_URL` - Ollama server URL
- `WEBSEARCH_QUERIES` - Search queries for maritime news

## Usage

```bash
# Generate report immediately
python main.py --now

# Run as daily scheduler (runs at configured time)
python main.py --serve

# Show help
python main.py --help
```

## Output

Reports are saved to `maritime_news/` folder:
- `YYYY-MM-DD_report.md` - Markdown source
- `YYYY-MM-DD_report.pdf` - PDF with embedded diagrams
- `YYYY-MM-DD_report_network.png` - Network diagram image

## Requirements

- Python 3.12+
- [Ollama](https://ollama.ai/) running locally with a model (e.g., `lfm2.5-thinking`)
- [Pandoc](https://pandoc.org/) for PDF conversion
- [Mermaid CLI](https://github.com/mermaid-js/mermaid-cli) for diagram rendering
