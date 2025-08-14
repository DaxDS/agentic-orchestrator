from __future__ import annotations
import json
from pathlib import Path
from typing import Any, Dict, List

class JSONMemory:
    def __init__(self, path: str = ".memory.json"):
        self.path = Path(path)
        if not self.path.exists():
            self._write({"events": []})

    def _read(self) -> Dict[str, Any]:
        return json.loads(self.path.read_text(encoding="utf-8"))

    def _write(self, data: Dict[str, Any]) -> None:
        self.path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

    def add(self, event: Dict[str, Any]) -> None:
        data = self._read()
        data["events"].append(event)
        self._write(data)

    def get_all(self) -> List[Dict[str, Any]]:
        return self._read()["events"]