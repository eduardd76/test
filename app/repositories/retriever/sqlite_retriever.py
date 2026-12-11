"""SQLite + sqlite-vec retriever for lite/dev mode."""
from __future__ import annotations
from typing import Optional
from app.repositories.retriever.base import VectorStoreRetriever, SearchResult
from app.config.settings import VectorStoreSettings


class SQLiteRetriever(VectorStoreRetriever):
    def __init__(self, settings: VectorStoreSettings):
        self._settings = settings

    async def create_collection(self, collection_name: str, dimension: int, **kwargs) -> None:
        pass  # Uses virtual table from sqlite-vec

    async def drop_collection(self, collection_name: str) -> None:
        pass

    async def upsert(self, collection_name: str, ids: list[str], vectors: list[list[float]], payloads: list[dict]) -> None:
        pass

    async def delete(self, collection_name: str, ids: list[str]) -> None:
        pass

    async def search(self, collection_name: str, query_vector: list[float], top_k: int = 10,
                     filter_: Optional[dict] = None, score_threshold: float = 0.0) -> list[SearchResult]:
        return []

    async def count(self, collection_name: str) -> int:
        return 0
