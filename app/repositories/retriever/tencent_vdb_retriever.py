"""Tencent VectorDB retriever (stub)."""
from __future__ import annotations
from typing import Optional
from app.repositories.retriever.base import VectorStoreRetriever, SearchResult
from app.config.settings import VectorStoreSettings


class TencentVDBRetriever(VectorStoreRetriever):
    def __init__(self, settings: VectorStoreSettings):
        self._url = settings.tencent_vdb_url
        self._api_key = settings.tencent_vdb_api_key

    async def create_collection(self, collection_name: str, dimension: int, **kwargs) -> None:
        raise NotImplementedError("Tencent VectorDB: implement with tcvectordb SDK")

    async def drop_collection(self, collection_name: str) -> None:
        raise NotImplementedError

    async def upsert(self, collection_name: str, ids: list[str], vectors: list[list[float]], payloads: list[dict]) -> None:
        raise NotImplementedError

    async def delete(self, collection_name: str, ids: list[str]) -> None:
        raise NotImplementedError

    async def search(self, collection_name: str, query_vector: list[float], top_k: int = 10,
                     filter_: Optional[dict] = None, score_threshold: float = 0.0) -> list[SearchResult]:
        raise NotImplementedError

    async def count(self, collection_name: str) -> int:
        raise NotImplementedError
