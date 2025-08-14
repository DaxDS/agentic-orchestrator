from .base import Agent, Task
from ..llm import get_llm, Message
from ..utils import clamp_text

class Summarizer(Agent):
    name = "summarizer"

    def __init__(self):
        self.llm = get_llm()

    def run(self, task: Task, context: dict) -> dict:
        notes = []
        for item in context.get("results", []):
            if isinstance(item, dict):
                for key in ("notes", "summary", "analysis", "comparison"):
                    if item.get(key):
                        notes.append(str(item[key]))
        joined = clamp_text("\n\n".join(notes), 6000)
        prompt = (
            "You are a precise technical writer. Create a clear, concise summary with bullet points, "
            "short paragraphs, and a concluding takeaway. Keep it factual.\n"
            "Ground all claims in the provided notes and include short source mentions in parentheses "
            "where useful (e.g., '(source: Wikipedia - ESP32)').\n\n"
            "SOURCE NOTES:\n" + joined
        )
        out = self.llm.chat([
            Message(role="system", content="You write concise, well-structured summaries."),
            Message(role="user", content=prompt),
        ])
        return {"agent": self.name, "task_id": task.id, "summary": out}
