from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from udaplay.rag.vector_store import VectorStoreManager


def fact_card(game: dict[str, Any]) -> str:
    return "".join([
        f"Title: {game.get('title','')}",
        f"Developer: {game.get('developer','')}",
        f"Publisher: {game.get('publisher','')}",
        f"Release date: {game.get('release_date','')}",
        f"Platforms: {', '.join(game.get('platforms', []) or [])}",
        f"Genres: {', '.join(game.get('genres', []) or [])}",
        f"Description: {game.get('description','')}".strip(),
    ])


def load_games_from_folder(folder: str) -> list[dict[str, Any]]:
    games: list[dict[str, Any]] = []
    for p in sorted(Path(folder).glob('*.json')):
        games.append(json.loads(p.read_text(encoding='utf-8')))
    return games


def ingest_folder(folder: str, store: VectorStoreManager) -> int:
    games = load_games_from_folder(folder)
    ids, docs, metas = [], [], []
    for g in games:
        gid = str(g.get('game_id') or g.get('title'))
        ids.append(gid)
        docs.append(fact_card(g))
        metas.append({
            'title': g.get('title',''),
            'developer': g.get('developer',''),
            'publisher': g.get('publisher',''),
            'release_date': g.get('release_date',''),
            'platforms': g.get('platforms', []) or [],
            'genres': g.get('genres', []) or [],
            'source': f"local:{folder}",
        })
    store.upsert(ids=ids, documents=docs, metadatas=metas)
    return len(ids)
