"""Minimal orchestrator implementation wiring agents and tools."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from .agent import BaseAgent, create_default_agent
from .tools import Tool, build_tool_map, run_tool, DEFAULT_TOOLS


@dataclass
class Orchestrator:
    """
    A minimal orchestrator that:
    - Runs an agent on a user prompt
    - Executes any tool calls returned by the agent
    - Feeds tool results back into the agent for a follow-up turn
    - Maintains a simple conversation memory
    """

    agent: BaseAgent
    tools: List[Tool] = field(default_factory=lambda: list(DEFAULT_TOOLS))
    max_turns: int = 3
    memory: List[Dict[str, Any]] = field(default_factory=list)

    def __post_init__(self):
        self.tool_map = build_tool_map(self.tools)

    def _build_context(self) -> Dict[str, Any]:
        return {"memory": self.memory}

    def _append_message(self, role: str, content: str) -> None:
        self.memory.append({"role": role, "content": content})

    def run(self, user_prompt: str) -> Dict[str, Any]:
        """
        Run the orchestration loop for a single user prompt.

        Returns a dict with:
          - "output": final agent output (str)
          - "memory": full conversation memory
          - "turns": number of agent turns executed
        """
        self._append_message("user", user_prompt)

        prompt = user_prompt
        turns_run = 0

        for turn in range(self.max_turns):
            turns_run += 1
            context = self._build_context()

            agent_response = self.agent(prompt, context=context)
            output = agent_response.get("output", "")
            tool_calls = agent_response.get("tool_calls") or []

            if not tool_calls:
                self._append_message("assistant", output)
                return {
                    "output": output,
                    "memory": self.memory,
                    "turns": turns_run,
                }

            tool_results = []
            for tc in tool_calls:
                name = tc.get("name")
                arguments = tc.get("arguments") or {}
                if name not in self.tool_map:
                    tool_results.append(
                        {"name": name, "error": f"Unknown tool: {name}"}
                    )
                    continue

                tool = self.tool_map[name]
                try:
                    result = run_tool(tool, arguments, context=context)
                    tool_results.append({"name": name, "result": result})
                except Exception as e:
                    tool_results.append({"name": name, "error": str(e)})

            tool_summary = "\n".join(
                [
                    f"- {tr['name']}: {tr.get('result') or tr.get('error')}"
                    for tr in tool_results
                ]
            )
            prompt = (
                f"Previous user input: {user_prompt}\n"
                f"Agent output: {output}\n"
                f"Tool results:\n{tool_summary}\n"
                "Continue with a concise final answer for the user."
            )

        final_output = output or "Orchestrator reached max turns without a final answer."
        self._append_message("assistant", final_output)
        return {
            "output": final_output,
            "memory": self.memory,
            "turns": turns_run,
        }


def create_default_orchestrator() -> Orchestrator:
    """Factory to create a default orchestrator with stub agent and tools."""
    return Orchestrator(agent=create_default_agent(), tools=list(DEFAULT_TOOLS))


def run_agent_loop() -> None:
    """
    Simple CLI loop to interact with the orchestrator in the terminal.

    Type 'quit' or 'exit' to stop.
    """
    orch = create_default_orchestrator()
    print("Orchestrator starter (type 'quit' or 'exit' to stop)")

    while True:
        user_input = input("\nYou: ").strip()
        if user_input.lower() in ("quit", "exit", "q"):
            print("Goodbye!")
            break

        if not user_input:
            continue

        result = orch.run(user_input)
        print(f"Assistant: {result['output']}")
