from __future__ import annotations
import os
from typing import Dict, Any, List
from .base import Agent, Task
from ..llm import get_llm, Message
from ..utils import clamp_text

class Verdict(Agent):
    name = "verdict"

    def __init__(self):
        self.llm = get_llm()

    def run(self, task: Task, context: Dict[str, Any]) -> Dict[str, Any]:
        notes: List[str] = []
        for item in context.get("results", []):
            if isinstance(item, dict):
                for key in ("notes", "summary", "analysis", "comparison"):
                    if item.get(key):
                        notes.append(str(item[key]))
        joined = clamp_text("\n\n".join(notes), 6000)
        if os.getenv("OFFLINE_SUMMARY") == "1":
            return {"agent": self.name, "task_id": task.id, "summary": "Verdict: N/A\n- offline mode"}
        prompt = (
            "Given the notes, choose EXACTLY ONE winner. Start with 'Verdict: <Name>' on the first line, "
            "then provide 2–3 bullet justifications grounded in the notes. No ties, no hedging.\n\nSOURCE NOTES:\n" + joined
        )
        out = self.llm.chat([
            Message(role="system", content="You make clear, defensible decisions."),
            Message(role="user", content=prompt),
        ])
        return {"agent": self.name, "task_id": task.id, "summary": out}