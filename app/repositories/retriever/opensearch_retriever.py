"""OpenSearch vector store retriever."""
from __future__ import annotations
from typing import Optional
from app.repositories.retriever.base import VectorStoreRetriever, SearchResult
from app.config.settings import VectorStoreSettings


class OpenSearchRetriever(VectorStoreRetriever):
    def __init__(self, settings: VectorStoreSettings):
        from opensearchpy import OpenSearch
        self._client = OpenSearch(
            hosts=settings.opensearch_addresses.split(","),
            http_auth=(settings.opensearch_username, settings.opensearch_password) if settings.opensearch_username else None,
            use_ssl="https" in settings.opensearch_addresses,
            verify_certs=False,
        )

    async def create_collection(self, collection_name: str, dimension: int, **kwargs) -> None:
        if self._client.indices.exists(index=collection_name):
            return
        body = {
            "settings": {"index": {"knn": True}},
            "mappings": {"properties": {
                "embedding": {"type": "knn_vector", "dimension": dimension, "method": {
                    "name": "hnsw", "space_type": "cosinesimil", "engine": "nmslib"
                }},
                "knowledge_id": {"type": "keyword"},
                "knowledge_base_id": {"type": "keyword"},
                "content": {"type": "text"},
                "metadata": {"type": "object", "enabled": False},
            }},
        }
        self._client.indices.create(index=collection_name, body=body)

    async def drop_collection(self, collection_name: str) -> None:
        self._client.indices.delete(index=collection_name, ignore=[404])

    async def upsert(self, collection_name: str, ids: list[str], vectors: list[list[float]], payloads: list[dict]) -> None:
        from opensearchpy.helpers import bulk
        actions = [{"_index": collection_name, "_id": id_, "_source": {**p, "embedding": v}} for id_, v, p in zip(ids, vectors, payloads)]
        bulk(self._client, actions)

    async def delete(self, collection_name: str, ids: list[str]) -> None:
        from opensearchpy.helpers import bulk
        actions = [{"_op_type": "delete", "_index": collection_name, "_id": id_} for id_ in ids]
        bulk(self._client, actions, raise_on_error=False)

    async def search(self, collection_name: str, query_vector: list[float], top_k: int = 10,
                     filter_: Optional[dict] = None, score_threshold: float = 0.0) -> list[SearchResult]:
        query = {"knn": {"embedding": {"vector": query_vector, "k": top_k}}}
        if filter_ and "knowledge_base_id" in filter_:
            query = {"bool": {"must": [query], "filter": [{"term": {"knowledge_base_id": filter_["knowledge_base_id"]}}]}}
        body = {"query": query, "size": top_k, "_source": ["knowledge_id", "knowledge_base_id", "content", "metadata"]}
        resp = self._client.search(index=collection_name, body=body)
        return [
            SearchResult(
                chunk_id=h["_id"], knowledge_id=h["_source"].get("knowledge_id", ""),
                knowledge_base_id=h["_source"].get("knowledge_base_id", ""),
                content=h["_source"].get("content", ""), score=h.get("_score", 0),
                metadata=h["_source"].get("metadata", {}),
            )
            for h in resp["hits"]["hits"] if h.get("_score", 0) >= score_threshold
        ]

    async def count(self, collection_name: str) -> int:
        return self._client.count(index=collection_name).get("count", 0)
