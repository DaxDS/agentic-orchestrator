from __future__ import annotations
from pydantic import BaseModel
from typing import List
from .llm import get_llm, Message
import json, re

ALLOWED_PREFIXES = ("research:", "analyze", "compare", "summarize", "verdict")

class PlanItem(BaseModel):
    id: str
    description: str
    depends_on: list[str] = []

class Planner:
    """Planner that prefers LLM planning, with robust parsing and a safe fallback.
    - Enforces allowed prefixes.
    - Caps tasks to max_tasks.
    - Ensures an 'analyze' step exists after research.
    - Validates/repairs dependency ids.
    """

    def __init__(self, use_llm: bool = True, max_tasks: int = 5):
        self.use_llm = use_llm
        self.max_tasks = max_tasks
        self.llm = get_llm()

    # ---------------------------- helpers ---------------------------- #
    def _fallback(self, goal: str) -> List[PlanItem]:
        goal = goal.strip()
        return [
            PlanItem(id="t1", description=f"research: {goal}", depends_on=[]),
            PlanItem(id="t2", description="analyze: extract key factors from research", depends_on=["t1"]),
            PlanItem(id="t3", description="summarize: condense findings", depends_on=["t2"]),
        ]

    def _coerce(self, items: List[PlanItem]) -> List[PlanItem]:
        out: List[PlanItem] = []
        seen: set[str] = set()
        # 1) normalize ids/desc, enforce prefixes, cap to max
        for idx, it in enumerate(items[: self.max_tasks], start=1):
            tid = (it.id or f"t{idx}").strip()
            if not re.fullmatch(r"t\d+", tid):
                tid = f"t{idx}"
            desc = (it.description or "").strip()
            if not desc:
                continue
            if not desc.startswith(ALLOWED_PREFIXES):
                desc = f"research: {desc}"
            deps = [d for d in (it.depends_on or []) if isinstance(d, str)]
            out.append(PlanItem(id=tid, description=desc, depends_on=deps))
            seen.add(tid)
        # 2) drop invalid/self deps
        fixed: List[PlanItem] = []
        for it in out:
            deps = [d for d in it.depends_on if d in seen and d != it.id]
            fixed.append(PlanItem(id=it.id, description=it.description, depends_on=deps))
        # 3) ensure an analyze step exists (after last research)
        if not any(it.description.startswith("analyze") for it in fixed):
            last_research = None
            for it in fixed:
                if it.description.startswith("research:"):
                    last_research = it.id
            insert_dep = [last_research] if last_research else []
            next_id = f"t{len(fixed) + 1}"
            fixed.append(
                PlanItem(
                    id=next_id,
                    description="analyze: extract key factors from research",
                    depends_on=insert_dep,
                )
            )
        return fixed[: self.max_tasks]

    def _parse_llm_json(self, text: str) -> List[PlanItem]:
        # extract the first JSON array if extra text slips in
        m = re.search(r"\[[\s\S]*\]", text)
        s = m.group(0) if m else text
        data = json.loads(s)
        items = [PlanItem(**obj) for obj in data]
        return self._coerce(items)

    # ----------------------------- main ------------------------------ #
    def make_plan(self, goal: str) -> List[PlanItem]:
        if not self.use_llm:
            return self._fallback(goal)

        system = (
            "You are a planning assistant. Output STRICT JSON array only; no prose. "
            f"Create at most {self.max_tasks} tasks to achieve the user's goal. "
            "Use ONLY these prefixes in description: 'research:', 'analyze', 'compare', 'summarize', 'verdict'. "
            "Always include an 'analyze' step after research before compare/summarize/verdict. "
            "Each task must have fields: id (t1..), description (string), depends_on (array of ids). "
            "Ensure dependencies reference earlier task ids."
        )
        user = (
            "Goal: " + goal + "\n\n"
            "Example output:\n"
            "[\n"
            "  {\"id\":\"t1\", \"description\": \"research: <topic A>\", \"depends_on\": []},\n"
            "  {\"id\":\"t2\", \"description\": \"research: <topic B>\", \"depends_on\": []},\n"
            "  {\"id\":\"t3\", \"description\": \"analyze: extract key factors\", \"depends_on\": [\"t1\", \"t2\"]},\n"
            "  {\"id\":\"t4\", \"description\": \"compare: <A vs B>\", \"depends_on\": [\"t3\"]},\n"
            "  {\"id\":\"t5\", \"description\": \"verdict: choose one and justify\", \"depends_on\": [\"t4\"]}\n"
            "]"
        )

        try:
            raw = self.llm.chat([
                Message(role="system", content=system),
                Message(role="user", content=user),
            ])
            return self._parse_llm_json(raw)
        except Exception:
            return self._fallback(goal)
