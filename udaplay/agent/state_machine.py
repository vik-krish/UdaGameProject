from __future__ import annotations

from enum import Enum

from udaplay.config import settings
from udaplay.agent.tools_retrieve import retrieve_game
from udaplay.agent.tools_eval import evaluate_retrieval
from udaplay.agent.tools_web import game_web_search
from udaplay.agent.web_facts import parse_web_facts
from udaplay.memory.store import MemoryStore
from udaplay.report.reporting import Report, Source, label
from udaplay.rag.vector_store import VectorStoreManager


class State(str, Enum):
    START = 'START'
    RETRIEVE_LOCAL = 'RETRIEVE_LOCAL'
    EVALUATE = 'EVALUATE'
    WEB_SEARCH = 'WEB_SEARCH'
    PERSIST = 'PERSIST'
    GENERATE = 'GENERATE'
    END = 'END'


def run_agent(question: str) -> Report:
    trace: list[str] = []
    notes: list[str] = []
    sources: list[Source] = []

    state = State.START
    local_hits = []
    eval_res = None
    web_hits = []

    memory = MemoryStore()
    store = VectorStoreManager()

    while state != State.END:
        trace.append(state.value)

        if state == State.START:
            state = State.RETRIEVE_LOCAL

        elif state == State.RETRIEVE_LOCAL:
            local_hits = retrieve_game(question)
            for h in local_hits[:3]:
                sources.append(Source('local', h.id, h.metadata.get('title')))
            state = State.EVALUATE

        elif state == State.EVALUATE:
            eval_res = evaluate_retrieval(question, local_hits, settings.retrieval_threshold)
            notes.extend(eval_res.reasons)
            state = State.GENERATE if eval_res.sufficient else State.WEB_SEARCH

        elif state == State.WEB_SEARCH:
            web_hits = game_web_search(question, max_results=5, search_depth='basic')
            for w in web_hits[:4]:
                sources.append(Source('web', w.url, w.title))
            state = State.PERSIST

        elif state == State.PERSIST:
            parsed = parse_web_facts(question, web_hits)
            if parsed:
                memory.add_facts([p.fact for p in parsed])
                notes.append(f'Persisted {len(parsed)} fact(s) to long-term memory.')

                # Optionally upsert a small web-derived document into Chroma for future retrieval
                ids, docs, metas = [], [], []
                for i, p in enumerate(parsed[:5]):
                    ids.append(f"webfact:{i}:{p.fact.subject}:{p.fact.predicate}")
                    docs.append(t"Subject: {p.fact.subject} Predicate: {p.fact.predicate} Object: {p.fact.obj} Source: {p.fact.source_url}")
                    metas.append({'source': 'web', 'url': p.fact.source_url, 'subject': p.fact.subject, 'predicate': p.fact.predicate})
                store.upsert(ids=ids, documents=docs, metadatas=metas)
            else:
                notes.append('No conservative facts parsed from web results (nothing persisted).')
            state = State.GENERATE

        elif state == State.GENERATE:
            # Deterministic answer construction from best available evidence.
            answer_parts: list[str] = []

            if local_hits:
                top = local_hits[0]
                md = top.metadata
                # Try to match common question forms
                q = question.lower()
                if 'develop' in q:
                    answer_parts.append(f"Developer: {md.get('developer','Unknown')}")
                if 'publish' in q:
                    answer_parts.append(f"Publisher: {md.get('publisher','Unknown')}")
                if 'when' in q or 'release' in q:
                    answer_parts.append(f"Release date: {md.get('release_date','Unknown')}")
                if 'platform' in q or 'launched' in q:
                    plats = md.get('platforms', []) or []
                    answer_parts.append(f"Platforms: {', '.join(plats) if plats else 'Unknown'}")

                if not answer_parts:
                    # Provide a compact summary
                    plats = md.get('platforms', []) or []
                    genres = md.get('genres', []) or []
                    answer_parts.append(f"{md.get('title','Game')} — {', '.join(genres) if genres else 'genre unknown'}; platforms: {', '.join(plats) if plats else 'unknown'}")

            if (not answer_parts) and web_hits:
                # Fall back to a cautious web-based summary.
                answer_parts.append('I could not confidently answer from the internal dataset; here is relevant web context:')
                for w in web_hits[:3]:
                    answer_parts.append(f"- {w.title} ({w.url})")

            if not answer_parts:
                answer_parts.append('No answer found in local dataset and web search returned insufficient evidence.')

            conf = eval_res.confidence if eval_res else 0.0
            # Boost slightly if we used web and parsed facts
            if web_hits and any(s.type == 'web' for s in sources):
                conf = min(1.0, conf + 0.10)

            report = Report(
                question=question,
                answer=''.join(answer_parts),
                confidence=conf,
                confidence_label=label(conf),
                sources=sources,
                trace=trace,
                notes=notes,
            )
            return report

        else:
            state = State.END

    # Fallback (should not happen)
    return Report(question, 'Unexpected termination.', 0.0, label(0.0), sources, trace, notes)
