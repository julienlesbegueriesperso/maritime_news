from ddgs import DDGS
from ddgs.exceptions import DDGSException
from dataclasses import dataclass
from typing import Optional


@dataclass
class SearchResult:
    title: str
    url: str
    date: Optional[str]
    body: str
    source: str = "websearch"


def web_search(query: str, max_results: int = 5) -> list[SearchResult]:
    results = []
    try:
        ddgs = DDGS()
        search_results = ddgs.text(query, max_results=max_results)
        for r in search_results:
            results.append(SearchResult(
                title=r.get("title", "N/A"),
                url=r.get("href", "N/A"),
                date=r.get("date", ""),
                body=r.get("body", r.get("snippet", "")),
            ))
    except DDGSException:
        pass
    return results


def news_search(query: str, max_results: int = 5) -> list[SearchResult]:
    results = []
    try:
        ddgs = DDGS()
        search_results = ddgs.news(query, max_results=max_results)
        for r in search_results:
            results.append(SearchResult(
                title=r.get("title", "N/A"),
                url=r.get("href", "N/A"),
                date=r.get("date", ""),
                body=r.get("body", r.get("snippet", "")),
            ))
    except DDGSException:
        pass
    return results
