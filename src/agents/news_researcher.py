from __future__ import annotations
import os
from typing import Dict, Any
from .base import Agent, Task
from ..tools.news import NewsClient

class NewsResearcher(Agent):
    name = "news_researcher"

    def __init__(self):
        self.client = NewsClient()

    def run(self, task: Task, context: Dict[str, Any]) -> Dict[str, Any]:
        topic = task.description.replace("news:", "").replace("research:", "").strip()

        offline = os.getenv("OFFLINE_NEWS") == "1" or not os.getenv("NEWS_API_KEY")
        if offline:
            return {
                "agent": self.name,
                "task_id": task.id,
                "topic": topic,
                "notes": "[news] offline or NEWS_API_KEY not set; skipping live news.",
            }

        try:
            arts = self.client.search(topic, page_size=5)
            if not arts:
                return {"agent": self.name, "task_id": task.id, "topic": topic, "notes": "[news] no results"}

            lines = []
            for a in arts:
                title = (a.get("title") or "").strip()
                src = ((a.get("source") or {}).get("name") or "").strip()
                date = (a.get("publishedAt") or "")[:10]
                desc = (a.get("description") or "").strip()
                if title:
                    lines.append(f"- {title} — {src} ({date})\n  {desc}")

            return {
                "agent": self.name,
                "task_id": task.id,
                "topic": topic,
                "notes": "Top news:\n" + "\n".join(lines),
            }
        except Exception as e:
            return {"agent": self.name, "task_id": task.id, "topic": topic, "notes": f"[news] error: {e}"}
