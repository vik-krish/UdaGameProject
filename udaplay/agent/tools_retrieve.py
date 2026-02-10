from __future__ import annotations

from udaplay.config import settings
from udaplay.rag.vector_store import VectorStoreManager, SearchHit


def retrieve_game(query: str) -> list[SearchHit]:
    store = VectorStoreManager()
    return store.query(query_text=query, k=settings.top_k)
