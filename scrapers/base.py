from dataclasses import dataclass
from typing import Optional

import requests
from bs4 import BeautifulSoup


@dataclass
class Article:
    title: str
    url: str
    source: str
    summary: Optional[str] = None


HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept-Encoding": "gzip, deflate, br",
    "Connection": "keep-alive",
    "Upgrade-Insecure-Requests": "1",
    "Sec-Fetch-Dest": "document",
    "Sec-Fetch-Mode": "navigate",
    "Sec-Fetch-Site": "none",
    "Sec-Fetch-User": "?1",
    "Cache-Control": "max-age=0",
}


def scrape_url(url: str, selectors: dict, source_name: str) -> list[Article]:
    articles = []
    try:
        response = requests.get(url, headers=HEADERS, timeout=15)
        response.raise_for_status()
    except Exception as e:
        print(str(e))
        return []

    soup = BeautifulSoup(response.text, "html.parser")

    for selector_name, selector_config in selectors.items():
        elements = soup.select(selector_config["container"])
        title_tag = selector_config.get("title_tag", "h3")

        for elem in elements[: selector_config.get("limit", 10)]:
            title = ""
            link = ""

            if title_tag:
                if title_elem := elem.select_one(title_tag):
                    title = title_elem.get_text(strip=True)
            else:
                title = elem.get_text(strip=True).split("\n")[0][:100]

            link = elem.get("href", "")
            if not link:
                link_elem = elem.select_one("a")
                if link_elem:
                    link = link_elem.get("href", "")

            if link and not str(link).startswith("http"):
                from urllib.parse import urljoin

                link = urljoin(url, link)  # type: ignore

            if title and link and title not in [a.title for a in articles]:
                articles.append(Article(title=title, url=link, source=source_name))  # type: ignore

    return articles
