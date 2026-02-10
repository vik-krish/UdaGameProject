from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable

import chromadb
from chromadb.config import Settings as ChromaSettings

from udaplay.config import settings
from udaplay.rag.embeddings import embed_text


@dataclass
class SearchHit:
    id: str
    document: str
    metadata: dict[str, Any]
    distance: float | None = None


class VectorStoreManager:
    """Reusable manager for a ChromaDB collection."""

    def __init__(self, path: str | None = None, collection_name: str | None = None):
        self.path = path or settings.chroma_path
        self.collection_name = collection_name or settings.chroma_collection

        # PersistentClient stores on disk at the provided path
        self.client = chromadb.PersistentClient(path=self.path)
        self.collection = self.client.get_or_create_collection(name=self.collection_name)

    def upsert(self, *, ids: list[str], documents: list[str], metadatas: list[dict[str, Any]]):
        # Provide embeddings explicitly so retrieval uses the same embedding model
        embs = [embed_text(d) for d in documents]
        self.collection.upsert(ids=ids, documents=documents, metadatas=metadatas, embeddings=embs)

    def query(self, query_text: str, k: int = 5) -> list[SearchHit]:
        q_emb = embed_text(query_text)
        res = self.collection.query(query_embeddings=[q_emb], n_results=k, include=['documents','metadatas','distances'])

        hits: list[SearchHit] = []
        ids = (res.get('ids') or [[]])[0]
        docs = (res.get('documents') or [[]])[0]
        metas = (res.get('metadatas') or [[]])[0]
        dists = (res.get('distances') or [[]])[0]

        for i in range(len(ids)):
            hits.append(SearchHit(id=ids[i], document=docs[i], metadata=metas[i] or {}, distance=dists[i] if dists else None))
        return hits

    def get_by_id(self, game_id: str) -> SearchHit | None:
        res = self.collection.get(ids=[game_id], include=['documents','metadatas'])
        if not res.get('ids'):
            return None
        return SearchHit(id=res['ids'][0], document=res['documents'][0], metadata=res['metadatas'][0] or {}, distance=None)
