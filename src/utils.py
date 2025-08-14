from __future__ import annotations
from typing import Iterable

def clamp_text(text: str, max_chars: int = 8000) -> str:
    return text if len(text) <= max_chars else text[: max_chars - 3] + "..."

def bullets(items: Iterable[str]) -> str:
    return "\n".join(f"- {i}" for i in items)