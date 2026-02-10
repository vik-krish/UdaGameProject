from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class Source:
    type: str   # local | web | memory
    ref: str    # game_id or url
    title: str | None = None


@dataclass
class Report:
    question: str
    answer: str
    confidence: float
    confidence_label: str
    sources: list[Source]
    trace: list[str]
    notes: list[str]

    def to_dict(self) -> dict[str, Any]:
        return {
            'question': self.question,
            'answer': self.answer,
            'confidence': self.confidence,
            'confidence_label': self.confidence_label,
            'sources': [s.__dict__ for s in self.sources],
            'trace': self.trace,
            'notes': self.notes,
        }


def label(conf: float) -> str:
    if conf >= 0.80:
        return 'High'
    if conf >= 0.60:
        return 'Medium'
    return 'Low'
