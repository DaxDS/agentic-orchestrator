from src.orchestrator import Orchestrator
from src.agents.base import Task

def test_compare_verdict_offline(monkeypatch):
    monkeypatch.setenv("OFFLINE_WIKI", "1")
    monkeypatch.setenv("OFFLINE_SUMMARY", "1")

    orch = Orchestrator()
    plan = [
        Task(id="t1", description="research: Lionel Messi", depends_on=[]),
        Task(id="t2", description="research: Cristiano Ronaldo", depends_on=[]),
        Task(id="t3", description="compare: Messi vs Ronaldo", depends_on=["t1", "t2"]),
        Task(id="t4", description="verdict: choose the better player", depends_on=["t3"]),
    ]
    out = orch.run_plan(plan)
    assert [r["agent"] for r in out] == ["web_researcher", "web_researcher", "comparator", "verdict"]