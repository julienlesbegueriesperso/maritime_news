from .base import scrape_url, Article


def scrape_maritime_executive() -> list[Article]:
    selectors = {
        "topstories": {"container": ".topstory-articles article", "title_tag": None, "limit": 15},
        "all_articles": {"container": "article", "title_tag": None, "limit": 15},
    }
    articles = scrape_url(
        "https://www.maritime-executive.com/",
        selectors,
        "Maritime Executive"
    )
    return articles
