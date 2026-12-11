"""Milvus vector store retriever."""
from __future__ import annotations
from typing import Optional
from app.repositories.retriever.base import VectorStoreRetriever, SearchResult
from app.config.settings import VectorStoreSettings


class MilvusRetriever(VectorStoreRetriever):
    def __init__(self, settings: VectorStoreSettings):
        from pymilvus import MilvusClient
        self._client = MilvusClient(
            uri=settings.milvus_address,
            token=settings.milvus_token or None,
            db_name=settings.milvus_db_name,
        )

    async def create_collection(self, collection_name: str, dimension: int, **kwargs) -> None:
        from pymilvus import CollectionSchema, FieldSchema, DataType
        if self._client.has_collection(collection_name):
            return
        self._client.create_collection(
            collection_name=collection_name,
            dimension=dimension,
            metric_type="COSINE",
        )

    async def drop_collection(self, collection_name: str) -> None:
        self._client.drop_collection(collection_name)

    async def upsert(self, collection_name: str, ids: list[str], vectors: list[list[float]], payloads: list[dict]) -> None:
        data = [
            {"id": id_, "vector": vec, **payload}
            for id_, vec, payload in zip(ids, vectors, payloads)
        ]
        self._client.upsert(collection_name=collection_name, data=data)

    async def delete(self, collection_name: str, ids: list[str]) -> None:
        self._client.delete(collection_name=collection_name, ids=ids)

    async def search(self, collection_name: str, query_vector: list[float], top_k: int = 10,
                     filter_: Optional[dict] = None, score_threshold: float = 0.0) -> list[SearchResult]:
        filter_expr = ""
        if filter_ and "knowledge_base_id" in filter_:
            filter_expr = f'knowledge_base_id == "{filter_["knowledge_base_id"]}"'
        results = self._client.search(
            collection_name=collection_name,
            data=[query_vector],
            limit=top_k,
            filter=filter_expr or None,
            output_fields=["knowledge_id", "knowledge_base_id", "content", "metadata"],
        )
        out = []
        for hits in results:
            for hit in hits:
                if hit.get("distance", 0) >= score_threshold:
                    entity = hit.get("entity", {})
                    out.append(SearchResult(
                        chunk_id=str(hit["id"]),
                        knowledge_id=entity.get("knowledge_id", ""),
                        knowledge_base_id=entity.get("knowledge_base_id", ""),
                        content=entity.get("content", ""),
                        score=float(hit.get("distance", 0)),
                        metadata=entity.get("metadata", {}),
                    ))
        return out

    async def count(self, collection_name: str) -> int:
        stats = self._client.get_collection_stats(collection_name)
        return stats.get("row_count", 0)

    async def close(self) -> None:
        self._client.close()
