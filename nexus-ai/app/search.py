from ddgs import DDGS
from app.config import get_settings


def web_search(query: str) -> list[dict[str, str]]:
    settings = get_settings()
    try:
        results = DDGS().text(query, max_results=settings.max_search_results)
        return [
            {"title": str(item.get("title", "")), "url": str(item.get("href", "")),
             "snippet": str(item.get("body", ""))}
            for item in results if item.get("href")
        ]
    except Exception:
        return []
