from .base import scrape_url, Article


def scrape_tradewinds() -> list[Article]:
    selectors = {
        "cards": {"container": ".dn-teaser-card-b", "limit": 15},
    }
    articles = scrape_url(
        "https://www.tradewindsnews.com/",
        selectors,
        "TradeWinds"
    )
    return articles
