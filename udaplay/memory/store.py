from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from udaplay.config import settings


@dataclass
class MemoryFact:
    subject: str          # e.g., 'Rockstar Games'
    predicate: str        # e.g., 'working_on'
    obj: str              # e.g., 'GTA VI'
    source_url: str


class MemoryStore:
    def __init__(self, path: str | None = None):
        self.path = Path(path or settings.memory_path)
        if not self.path.exists():
            self.path.write_text(json.dumps({'facts': []}, indent=2), encoding='utf-8')

    def load(self) -> dict[str, Any]:
        return json.loads(self.path.read_text(encoding='utf-8'))

    def add_facts(self, facts: list[MemoryFact]) -> None:
        data = self.load()
        existing = data.get('facts', [])
        for f in facts:
            existing.append({
                'subject': f.subject,
                'predicate': f.predicate,
                'object': f.obj,
                'source_url': f.source_url,
            })
        data['facts'] = existing
        self.path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding='utf-8')

    def find(self, subject: str) -> list[dict[str, Any]]:
        data = self.load()
        out = []
        for f in data.get('facts', []):
            if f.get('subject','').lower() == subject.lower():
                out.append(f)
        return out
