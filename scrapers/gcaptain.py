from .base import scrape_url, Article


def scrape_gcaptain() -> list[Article]:
    selectors = {
        "cards": {"container": ".corporate-news-card", "limit": 15},
    }
    articles = scrape_url(
        "https://gcaptain.com/",
        selectors,
        "gCaptain"
    )
    return articles
