from __future__ import annotations
import os, re
from typing import Dict, Any, List
from .base import Agent, Task
from ..tools.wiki import WikiClient

ALIASES = {
    "messi": "Lionel Messi",
    "lionel messi": "Lionel Messi",
    "ronaldo": "Cristiano Ronaldo",
    "cristiano ronaldo": "Cristiano Ronaldo",
    "esp32": "ESP32",
}

VAGUE_TAILS = r"(career|achievements?|statistics|features|history|current|global(ly)?|opinion|polls?|leaders?)\b.*"

def _normalize_topic(raw: str) -> str:
    t = raw.strip()
    t = re.sub(r"'s\b.*", "", t).strip()
    t = re.sub(VAGUE_TAILS, "", t, flags=re.I).strip(" :")
    return ALIASES.get(t.lower(), t or raw)

def _split_comparison(q: str) -> List[str]:
    parts = re.split(r"\s+vs\.?\s+|\s+versus\s+|\s+and\s+", q, flags=re.I)
    return [p.strip() for p in parts if p.strip()] if len(parts) == 2 else [q]

def _first_sentences(text: str, n: int = 2) -> str:
    pieces = re.split(r"(?<=[.!?])\s+", text.strip())
    return " ".join(pieces[:n]).strip()

class WebResearcher(Agent):
    name = "web_researcher"

    def __init__(self):
        self.wiki = WikiClient()

    def run(self, task: Task, context: Dict[str, Any]) -> Dict[str, Any]:
        topic_raw = task.description.replace("research:", "").replace("news:", "").strip()
        parts = _split_comparison(topic_raw)
        parts = [_normalize_topic(p) for p in parts]

        if os.getenv("OFFLINE_WIKI") == "1":
            notes = " | ".join(f"[offline] {p}" for p in parts)
            return {"agent": self.name, "task_id": task.id, "topic": " & ".join(parts), "notes": notes}

        all_notes: List[str] = []
        for p in parts:
            items = self.wiki.fetch_items(p, topk=2)
            if not items:
                all_notes.append(f"- {p}: [no relevant summary]")
                continue
            for it in items:
                snippet = _first_sentences(it["summary"], 2)
                all_notes.append(f"- **{it['title']}** — {snippet} (source: {it['url']})")

        return {
            "agent": self.name,
            "task_id": task.id,
            "topic": " & ".join(parts),
            "notes": "\n".join(all_notes),
        }
