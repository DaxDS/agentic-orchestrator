from __future__ import annotations
import os
from typing import Dict, Any, List
from .base import Agent, Task
from ..llm import get_llm, Message
from ..utils import clamp_text

class Comparator(Agent):
    name = "comparator"

    def __init__(self):
        self.llm = get_llm()

    def run(self, task: Task, context: Dict[str, Any]) -> Dict[str, Any]:
        subject = task.description.replace("compare:", "").strip()
        notes: List[str] = []
        for item in context.get("results", []):
            if isinstance(item, dict):
                for key in ("notes", "summary", "analysis"):
                    if item.get(key):
                        notes.append(str(item[key]))
        joined = clamp_text("\n\n".join(notes), 6000)
        if os.getenv("OFFLINE_SUMMARY") == "1":
            return {"agent": self.name, "task_id": task.id, "comparison": f"[offline] comparison for {subject}"}
        prompt = (
            f"Compare the alternatives discussed in the notes about '{subject}'. "
            "Use clear criteria (e.g., performance, consistency, impact). "
            "Return a compact comparison and highlight 3 key differences.\n\nSOURCE NOTES:\n" + joined
        )
        out = self.llm.chat([
            Message(role="system", content="You are a rigorous evaluator."),
            Message(role="user", content=prompt),
        ])
        return {"agent": self.name, "task_id": task.id, "comparison": out}