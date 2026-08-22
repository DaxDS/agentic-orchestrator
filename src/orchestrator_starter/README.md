# Orchestrator Starter (Reference Implementation)

This subpackage provides a minimal, self-contained reference for an agentic orchestrator:
- `agent.py`: Base agent interface and a simple LLM-backed agent stub
- `tools.py`: Tool registry and example tools (echo, add, web-search stub)
- `orchestrator.py`: Main orchestration loop (single-turn and multi-turn with memory)
- `example_usage.py`: Minimal usage examples

This is intentionally small and easy to adapt. You can replace the LLM stub with your real provider later.

## Quick start

```python
from orchestrator_starter.orchestrator import run_agent_loop

if __name__ == "__main__":
    run_agent_loop()
```

## Structure

- `Agent` (in `agent.py`): defines `__call__(self, prompt, context)` returning a dict with `"output"` and optional `"tool_calls"`.
- `Tool` (in `tools.py`): defines `name`, `description`, `input_schema`, and `fn(context, **kwargs)`.
- `Orchestrator` (in `orchestrator.py`): wires agents + tools, handles tool execution, and maintains simple conversation memory.

## Extending

- Add new tools in `tools.py` and register them in `DEFAULT_TOOLS`.
- Implement a real LLM agent by subclassing `BaseAgent` and overriding `__call__`.
- Swap the stub LLM in `agent.py` with your provider (e.g., OpenAI, Anthropic, local model).
