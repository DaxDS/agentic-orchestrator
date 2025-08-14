from __future__ import annotations
from typing import Dict, Any, List
from dataclasses import dataclass
from .agents.base import Task
from .agents.web_researcher import WebResearcher
from .agents.summarizer import Summarizer
from .agents.analyzer import Analyzer
from .agents.comparator import Comparator
from .agents.verdict import Verdict
from .agents.news_researcher import NewsResearcher
from .memory import JSONMemory
import re

@dataclass
class RegistryItem:
    match: str
    agent: Any

# Words that imply the user wants *up-to-date* info
TIME_SENSITIVE = re.compile(r"(current|latest|today|this week|this month|now|breaking|recent|just in|poll|ranking|approval|price|launched|released)", re.I)

class Orchestrator:
    def __init__(self, memory_path: str = ".memory.json"):
        # Canonical agent map
        self.agent_map: Dict[str, Any] = {
            "news:": NewsResearcher(),       # explicit news: prefix
            "research:": WebResearcher(),    # default encyclopedic research
            "analyze": Analyzer(),
            "compare": Comparator(),
            "summarize": Summarizer(),
            "verdict": Verdict(),
            "decide": Verdict(),
        }
        # Aliases that should be handled without failing
        self.summarize_aliases = {"final", "finalize", "combine"}
        self.memory = JSONMemory(memory_path)
        self.results: List[Dict[str, Any]] = []

    def _route_key(self, description: str) -> str:
        d = (description or "").strip().lower()
        # 1) Direct prefix routing
        if d.startswith("news:"):
            return "news:"
        # 2) Research but time-sensitive → news
        if d.startswith("research:") and TIME_SENSITIVE.search(d):
            return "news:"
        # 3) Regular prefix route
        for key in ("research:", "analyze", "compare", "summarize", "verdict"):
            if d.startswith(key):
                return key
        # 4) Aliases -> summarizer
        first = d.split()[0].rstrip(":") if d else ""
        if first in self.summarize_aliases:
            return "summarize"
        # 5) Safe default
        return "summarize"

    def dispatch(self, task: Task, context: Dict[str, Any]) -> Dict[str, Any]:
        key = self._route_key(task.description)
        agent = self.agent_map.get(key, self.agent_map["summarize"])
        return agent.run(task, context)

    def run_plan(self, plan: List[Task]) -> List[Dict[str, Any]]:
        id_to_result: Dict[str, Dict[str, Any]] = {}
        for t in plan:
            deps_ok = all(d in id_to_result for d in t.depends_on)
            if not deps_ok:
                missing = ", ".join([d for d in t.depends_on if d not in id_to_result])
                raise RuntimeError(f"Dependency not satisfied for {t.id}: {missing}")
            context = {"results": list(id_to_result.values())}
            result = self.dispatch(t, context)
            id_to_result[t.id] = result
            self.memory.add({"task": t.description, "result": result})
        self.results = list(id_to_result.values())
        return self.results