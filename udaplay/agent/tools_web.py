from __future__ import annotations

from dataclasses import dataclass

from udaplay.config import settings


@dataclass
class WebHit:
    title: str
    url: str
    content: str
    score: float | None = None


def game_web_search(query: str, *, max_results: int = 5, search_depth: str = 'basic') -> list[WebHit]:
    from tavily import TavilyClient

    client = TavilyClient(api_key=settings.tavily_api_key)
    resp = client.search(query=query, max_results=max_results, search_depth=search_depth)
    hits: list[WebHit] = []
    for r in resp.get('results', [])[:max_results]:
        hits.append(WebHit(
            title=r.get('title',''),
            url=r.get('url',''),
            content=r.get('content',''),
            score=r.get('score', None),
        ))
    return hits
