from __future__ import annotations

from typing import Optional


SUPPORTED_PROVIDERS = {
    "openai",
    "claude",
    "gemini",
    "deepseek",
    "nemotron",
    "openrouter",
    "ollama",
    "vllm",
    "best_available",
}


def route_task(task: str, preferred_provider: Optional[str] = None) -> str:
    """Route a task to a recommended provider.

    The routing is intentionally simple and deterministic so it can be expanded
    over time without changing the public API.
    """
    if preferred_provider:
        return preferred_provider

    task_lower = task.lower()
    if "architecture" in task_lower or "design" in task_lower:
        return "openai"
    if "debug" in task_lower or "fix" in task_lower or "bug" in task_lower:
        return "deepseek"
    if "document" in task_lower or "readme" in task_lower:
        return "claude"
    if "review" in task_lower:
        return "best_available"
    if "code" in task_lower or "implement" in task_lower:
        return "nemotron"
    return "openai"
