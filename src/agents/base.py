from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Any, List

@dataclass
class Task:
    id: str
    description: str
    depends_on: List[str]

class Agent:
    name: str = "agent"
    def run(self, task: Task, context: Dict[str, Any]) -> Dict[str, Any]:
        raise NotImplementedError