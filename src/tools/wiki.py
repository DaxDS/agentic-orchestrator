# src/tools/wiki.py
from __future__ import annotations
from typing import List, Dict, Tuple, Optional
import requests, json, os
from urllib.parse import quote

SUMMARY_URL = "https://en.wikipedia.org/api/rest_v1/page/summary/{}"
SEARCH_URL  = "https://en.wikipedia.org/w/rest.php/v1/search/page?q={}&limit={}"
RELATED_URL = "https://en.wikipedia.org/api/rest_v1/page/related/{}"
PAGE_URL    = "https://en.wikipedia.org/wiki/{}"

GENERIC_TITLES = {
    "statistics", "leadership", "politician", "reputation",
    "achievement", "achievements", "feature", "features",
}
DISAMBIG_HINTS = ("may refer to", "disambiguation")

class WikiCache:
    def __init__(self, path: str | None = None):
        self.path = path or os.getenv("WIKI_CACHE_PATH", ".wiki_cache.json")
        self._data: Dict[str, str] = {}
        if os.path.exists(self.path):
            try:
                self._data = json.loads(open(self.path, "r", encoding="utf-8").read())
            except Exception:
                self._data = {}

    def get(self, title: str) -> Optional[str]:
        return self._data.get(title)

    def set(self, title: str, extract: str) -> None:
        self._data[title] = extract
        try:
            open(self.path, "w", encoding="utf-8").write(json.dumps(self._data, ensure_ascii=False, indent=2))
        except Exception:
            pass

def _get(url: str) -> Optional[dict]:
    r = requests.get(url, timeout=12)
    if r.status_code == 200:
        return r.json()
    return None

def _fetch_summary_by_title(title: str, cache: WikiCache) -> Optional[Tuple[str, str]]:
    cached = cache.get(title)
    if cached:
        return cached, PAGE_URL.format(title.replace(" ", "_"))
    data = _get(SUMMARY_URL.format(quote(title)))
    if not data:
        return None
    text = (data.get("extract") or "").strip()
    if not text:
        return None
    lower = text.lower()
    if any(h in lower for h in DISAMBIG_HINTS):
        return None
    cache.set(title, text)
    return text, PAGE_URL.format(title.replace(" ", "_"))

def _search_titles(query: str, limit: int = 5) -> List[str]:
    data = _get(SEARCH_URL.format(quote(query), limit))
    if not data:
        return []
    pages = data.get("pages") or []
    titles: List[str] = []
    for p in pages:
        t = (p.get("title") or "").strip()
        if not t:
            continue
        if t.lower() in GENERIC_TITLES:
            continue
        titles.append(t)
    return titles

def _related_titles(title: str, limit: int = 3) -> List[str]:
    data = _get(RELATED_URL.format(quote(title)))
    if not data:
        return []
    pages = data.get("pages") or []
    out: List[str] = []
    for p in pages:
        t = (p.get("title") or "").strip()
        if t and t.lower() not in GENERIC_TITLES:
            out.append(t)
            if len(out) >= limit:
                break
    return out

class WikiClient:
    def __init__(self):
        self.cache = WikiCache()

    def fetch_items(self, query: str, topk: int = 3) -> List[Dict[str, str]]:
        """Return a list of {title, url, summary} for the best-matching pages."""
        titles = _search_titles(query, limit=max(5, topk))
        seen = set()
        items: List[Dict[str, str]] = []

        # Primary: top search results
        for t in titles:
            if t in seen:
                continue
            seen.add(t)
            got = _fetch_summary_by_title(t, self.cache)
            if got:
                summary, url = got
                items.append({"title": t, "url": url, "summary": summary})
            if len(items) >= topk:
                return items

        # Fallback: exact title
        if not items:
            got = _fetch_summary_by_title(query, self.cache)
            if got:
                summary, url = got
                items.append({"title": query, "url": url, "summary": summary})

        # Fallback 2: related to first found
        if items and len(items) < topk:
            rel = _related_titles(items[0]["title"], limit=topk - len(items))
            for rt in rel:
                if rt in seen:
                    continue
                seen.add(rt)
                got = _fetch_summary_by_title(rt, self.cache)
                if got:
                    summary, url = got
                    items.append({"title": rt, "url": url, "summary": summary})
                    if len(items) >= topk:
                        break
        return items

    # Back-compat for older agents
    def fetch_summary(self, topic: str) -> str:
        items = self.fetch_items(topic, topk=1)
        if items:
            return items[0]["summary"]
        return f"[wiki] no summary for '{topic}'"