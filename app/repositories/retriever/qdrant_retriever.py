"""Qdrant vector store retriever."""
from __future__ import annotations
from typing import Optional
from app.repositories.retriever.base import VectorStoreRetriever, SearchResult
from app.config.settings import VectorStoreSettings


class QdrantRetriever(VectorStoreRetriever):
    def __init__(self, settings: VectorStoreSettings):
        from qdrant_client import QdrantClient
        self._client = QdrantClient(
            host=settings.qdrant_host,
            port=settings.qdrant_port,
            api_key=settings.qdrant_api_key or None,
            prefer_grpc=settings.qdrant_grpc,
        )

    async def create_collection(self, collection_name: str, dimension: int, **kwargs) -> None:
        from qdrant_client.models import VectorParams, Distance
        if self._client.collection_exists(collection_name):
            return
        self._client.create_collection(
            collection_name=collection_name,
            vectors_config=VectorParams(size=dimension, distance=Distance.COSINE),
        )

    async def drop_collection(self, collection_name: str) -> None:
        self._client.delete_collection(collection_name)

    async def upsert(self, collection_name: str, ids: list[str], vectors: list[list[float]], payloads: list[dict]) -> None:
        from qdrant_client.models import PointStruct
        points = [
            PointStruct(id=id_, vector=vec, payload=payload)
            for id_, vec, payload in zip(ids, vectors, payloads)
        ]
        self._client.upsert(collection_name=collection_name, points=points)

    async def delete(self, collection_name: str, ids: list[str]) -> None:
        from qdrant_client.models import PointIdsList
        self._client.delete(collection_name=collection_name, points_selector=PointIdsList(points=ids))

    async def search(self, collection_name: str, query_vector: list[float], top_k: int = 10,
                     filter_: Optional[dict] = None, score_threshold: float = 0.0) -> list[SearchResult]:
        from qdrant_client.models import Filter, FieldCondition, MatchValue
        q_filter = None
        if filter_ and "knowledge_base_id" in filter_:
            q_filter = Filter(must=[FieldCondition(
                key="knowledge_base_id", match=MatchValue(value=filter_["knowledge_base_id"])
            )])
        hits = self._client.search(
            collection_name=collection_name,
            query_vector=query_vector,
            limit=top_k,
            query_filter=q_filter,
            score_threshold=score_threshold,
        )
        return [
            SearchResult(
                chunk_id=str(h.id),
                knowledge_id=h.payload.get("knowledge_id", ""),
                knowledge_base_id=h.payload.get("knowledge_base_id", ""),
                content=h.payload.get("content", ""),
                score=h.score,
                metadata=h.payload.get("metadata", {}),
            )
            for h in hits
        ]

    async def count(self, collection_name: str) -> int:
        info = self._client.get_collection(collection_name)
        return info.points_count or 0

    async def close(self) -> None:
        self._client.close()
