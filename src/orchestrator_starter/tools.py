"""Tool registry and example tools for the orchestrator starter."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional


@dataclass
class Tool:
    """A tool definition for the orchestrator."""

    name: str
    description: str
    input_schema: Dict[str, Any]
    fn: Callable[..., Any]


def echo_tool(context: Optional[Dict[str, Any]] = None, message: str = "") -> Dict[str, Any]:
    """Echo back the given message."""
    return {"result": f"Echo: {message}"}


def add_tool(context: Optional[Dict[str, Any]] = None, a: int = 0, b: int = 0) -> Dict[str, Any]:
    """Add two numbers."""
    return {"result": a + b}


def web_search_tool(context: Optional[Dict[str, Any]] = None, query: str = "") -> Dict[str, Any]:
    """
    Stub web search tool.

    In a real implementation, this would call a search API.
    Here we just return a fake result.
    """
    return {
        "result": f"[web_search stub] Results for: {query}",
        "hits": [
            {"title": f"Result 1 for {query}", "url": "https://example.com/1"},
            {"title": f"Result 2 for {query}", "url": "https://example.com/2"},
        ],
    }


DEFAULT_TOOLS: List[Tool] = [
    Tool(
        name="echo",
        description="Echo back the given message.",
        input_schema={
            "type": "object",
            "properties": {
                "message": {"type": "string", "description": "Message to echo"}
            },
            "required": ["message"],
        },
        fn=echo_tool,
    ),
    Tool(
        name="add",
        description="Add two numbers.",
        input_schema={
            "type": "object",
            "properties": {
                "a": {"type": "integer", "description": "First number"},
                "b": {"type": "integer", "description": "Second number"},
            },
            "required": ["a", "b"],
        },
        fn=add_tool,
    ),
    Tool(
        name="web_search",
        description="Search the web (stub implementation).",
        input_schema={
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search query"}
            },
            "required": ["query"],
        },
        fn=web_search_tool,
    ),
]


def build_tool_map(tools: Optional[List[Tool]] = None) -> Dict[str, Tool]:
    """Build a name -> Tool mapping for quick lookup."""
    if tools is None:
        tools = DEFAULT_TOOLS
    return {tool.name: tool for tool in tools}


def run_tool(
    tool: Tool,
    arguments: Dict[str, Any],
    context: Optional[Dict[str, Any]] = None,
) -> Any:
    """Execute a tool with the given arguments and context."""
    return tool.fn(context=context, **arguments)
