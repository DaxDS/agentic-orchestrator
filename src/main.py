from __future__ import annotations
import argparse
from rich import print
from .planner import Planner, PlanItem
from .orchestrator import Orchestrator
from .agents.base import Task

def to_tasks(items: list[PlanItem]) -> list[Task]:
    return [Task(id=i.id, description=i.description, depends_on=i.depends_on) for i in items]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--goal", required=True, help="High-level objective")
    parser.add_argument("--no-llm", action="store_true", help="Disable LLM planning and use fallback")
    args = parser.parse_args()

    planner = Planner(use_llm=not args.no_llm)
    plan_items = planner.make_plan(args.goal)

    print("[bold cyan]Plan[/bold cyan]")
    for i in plan_items:
        print(f" • {i.id}: {i.description} (deps: {','.join(i.depends_on) or '—'})")

    orch = Orchestrator()
    results = orch.run_plan(to_tasks(plan_items))

    print("\n[bold green]Results[/bold green]")
    for r in results:
        print(r)

if __name__ == "__main__":
    main()