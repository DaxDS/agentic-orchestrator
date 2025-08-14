from __future__ import annotations
import os
import requests
from typing import List

NEWS_URL = "https://newsapi.org/v2/everything"

class NewsClient:
    def __init__(self, api_key: str | None = None):
        self.api_key = api_key or os.getenv("NEWS_API_KEY")

    def search(self, query: str, page_size: int = 5, language: str = "en") -> List[dict]:
        if not self.api_key:
            raise RuntimeError("NEWS_API_KEY not set")
        params = {
            "q": query,
            "language": language,
            "pageSize": page_size,
            "sortBy": "publishedAt",
            "apiKey": self.api_key,
        }
        r = requests.get(NEWS_URL, params=params, timeout=15)
        r.raise_for_status()
        return r.json().get("articles", [])[:page_size]
