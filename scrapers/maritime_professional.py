from .base import scrape_url, Article


def scrape_maritime_professional() -> list[Article]:
    selectors = {
        "slides": {"container": ".slide", "limit": 10},
        "snippets": {"container": ".snippet-flex", "limit": 10},
    }
    articles = scrape_url(
        "https://www.maritimeprofessional.com/",
        selectors,
        "Maritime Professional"
    )
    return articles
