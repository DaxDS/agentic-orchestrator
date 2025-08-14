from __future__ import annotations
import os
from typing import Dict, Any, List
from .base import Agent, Task
from ..llm import get_llm, Message
from ..utils import clamp_text

class Analyzer(Agent):
    name = "analyzer"

    def __init__(self):
        self.llm = get_llm()

    def run(self, task: Task, context: Dict[str, Any]) -> Dict[str, Any]:
        notes: List[str] = []
        for item in context.get("results", []):
            if isinstance(item, dict):
                for key in ("notes", "summary"):
                    if item.get(key):
                        notes.append(str(item[key]))
        joined = clamp_text("\n\n".join(notes), 6000)
        if os.getenv("OFFLINE_SUMMARY") == "1":
            return {"agent": self.name, "task_id": task.id, "analysis": "[offline] analysis\n" + joined[:400]}
        prompt = (
            "Analyze the following research notes. Identify key factors, strengths/weaknesses, and any contradictions. "
            "Return a concise analysis with clear bullets and short paragraphs.\n\nSOURCE NOTES:\n" + joined
        )
        out = self.llm.chat([
            Message(role="system", content="You are a careful analyst."),
            Message(role="user", content=prompt),
        ])
        return {"agent": self.name, "task_id": task.id, "analysis": out}