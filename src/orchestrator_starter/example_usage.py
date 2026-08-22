"""Example usage of the orchestrator starter."""
from .orchestrator import create_default_orchestrator, run_agent_loop


def demo_programmatic_usage() -> None:
    """Demonstrate calling the orchestrator programmatically."""
    orch = create_default_orchestrator()

    examples = [
        "Hello, who are you?",
        "Add 3 and 5",
        "Search for Python async tutorials",
    ]

    for prompt in examples:
        print(f"\n--- Prompt: {prompt} ---")
        result = orch.run(prompt)
        print(f"Output: {result['output']}")
        print(f"Turns: {result['turns']}")


if __name__ == "__main__":
    run_agent_loop()

    # demo_programmatic_usage()
