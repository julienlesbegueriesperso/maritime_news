from .base import scrape_url, Article


def scrape_splash247() -> list[Article]:
    selectors = {
        "posts": {"container": ".widget-single-post-item", "title_tag": None, "limit": 15},
    }
    articles = scrape_url(
        "https://splash247.com/",
        selectors,
        "Splash247"
    )
    return articles
