from src.planner import Planner
from src.orchestrator import Orchestrator
from src.agents.base import Task

def test_smoke_rule_based():
    planner = Planner(use_llm=False)
    items = planner.make_plan("ESP32 overview")
    tasks = [Task(id=i.id, description=i.description, depends_on=i.depends_on) for i in items]
    orch = Orchestrator()
    out = orch.run_plan(tasks)
    assert len(out) ==