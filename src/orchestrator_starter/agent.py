"""Minimal agent definitions for the orchestrator starter."""
from __future__ import annotations

import json
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional


class BaseAgent(ABC):
    """Base agent interface for the orchestrator."""

    @abstractmethod
    def __call__(
        self, prompt: str, context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Run the agent on a prompt.

        Returns a dict with at least:
          - "output": str (the agent's textual response)
          - "tool_calls": Optional[List[Dict]] (tool calls to execute)
        """
        pass


class StubLLMAgent(BaseAgent):
    """
    A stub LLM agent that simulates tool usage without a real model.

    Behavior:
    - If the prompt contains "search for", it returns a tool call to `web_search`.
    - If the prompt contains "add" and two numbers, it returns a tool call to `add`.
    - Otherwise, it echoes the prompt.
    """

    def __call__(
        self, prompt: str, context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        prompt_lower = prompt.lower()

        # Simple heuristic for web search
        if "search for" in prompt_lower:
            query = prompt_lower.split("search for", 1)[1].strip()
            return {
                "output": f"I'll search for: {query}",
                "tool_calls": [
                    {"name": "web_search", "arguments": {"query": query}}
                ],
            }

        # Simple heuristic for addition
        if "add" in prompt_lower:
            # Very naive: try to find two integers in the prompt
            import re
            nums = re.findall(r"\d+", prompt)
            if len(nums) >= 2:
                a, b = int(nums[0]), int(nums[1])
                return {
                    "output": f"I'll add {a} and {b}",
                    "tool_calls": [
                        {"name": "add", "arguments": {"a": a, "b": b}}
                    ],
                }

        # Default: echo response, no tools
        return {
            "output": f"[StubLLMAgent] Received: {prompt}",
            "tool_calls": None,
        }


class EchoAgent(BaseAgent):
    """A trivial agent that just echoes the input."""

    def __call__(
        self, prompt: str, context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        return {
            "output": f"[EchoAgent] {prompt}",
            "tool_calls": None,
        }


def create_default_agent() -> BaseAgent:
    """Factory to create the default agent for examples."""
    return StubLLMAgent()
