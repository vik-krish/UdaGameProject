from __future__ import annotations

from dataclasses import dataclass

from udaplay.rag.vector_store import SearchHit


@dataclass
class RetrievalEval:
    confidence: float
    sufficient: bool
    reasons: list[str]


def evaluate_retrieval(query: str, hits: list[SearchHit], threshold: float) -> RetrievalEval:
    reasons: list[str] = []
    if not hits:
        return RetrievalEval(0.0, False, ['No local hits.'])

    # Chroma distances are lower-is-better for many setups; treat missing as weak.
    # We normalize into a 0..1 confidence using a simple heuristic.
    d0 = hits[0].distance
    if d0 is None:
        conf = 0.4
        reasons.append('No distance score returned; using conservative confidence.')
    else:
        # Map distance to similarity-ish confidence. This is heuristic and may be tuned.
        conf = max(0.0, min(1.0, 1.0 / (1.0 + float(d0))))

    # Ambiguity check via gap
    if len(hits) > 1 and hits[0].distance is not None and hits[1].distance is not None:
        gap = float(hits[1].distance) - float(hits[0].distance)
        if gap < 0.05:
            reasons.append('Top results are close; possible ambiguity.')

    sufficient = conf >= threshold
    if sufficient:
        reasons.append('Local evidence appears sufficient.')
    else:
        reasons.append('Local evidence is weak; web fallback recommended.')

    return RetrievalEval(conf, sufficient, reasons)
