"""Elasticsearch (v7/v8) vector store retriever."""
from __future__ import annotations
from typing import Optional
from app.repositories.retriever.base import VectorStoreRetriever, SearchResult
from app.config.settings import VectorStoreSettings


class ElasticsearchRetriever(VectorStoreRetriever):
    def __init__(self, settings: VectorStoreSettings):
        if settings.es_version >= 8:
            from elasticsearch import Elasticsearch
            self._client = Elasticsearch(
                settings.es_addresses.split(","),
                basic_auth=(settings.es_username, settings.es_password) if settings.es_username else None,
            )
        else:
            from elasticsearch import Elasticsearch
            self._client = Elasticsearch(
                settings.es_addresses.split(","),
                http_auth=(settings.es_username, settings.es_password) if settings.es_username else None,
            )
        self._version = settings.es_version

    async def create_collection(self, collection_name: str, dimension: int, **kwargs) -> None:
        if self._client.indices.exists(index=collection_name):
            return
        mapping = {
            "mappings": {
                "properties": {
                    "embedding": {"type": "dense_vector", "dims": dimension, "index": True, "similarity": "cosine"},
                    "knowledge_id": {"type": "keyword"},
                    "knowledge_base_id": {"type": "keyword"},
                    "content": {"type": "text"},
                    "metadata": {"type": "object", "enabled": False},
                }
            }
        }
        self._client.indices.create(index=collection_name, body=mapping)

    async def drop_collection(self, collection_name: str) -> None:
        self._client.indices.delete(index=collection_name, ignore=[404])

    async def upsert(self, collection_name: str, ids: list[str], vectors: list[list[float]], payloads: list[dict]) -> None:
        from elasticsearch.helpers import bulk
        actions = []
        for id_, vec, payload in zip(ids, vectors, payloads):
            actions.append({
                "_index": collection_name, "_id": id_,
                "_source": {**payload, "embedding": vec},
            })
        bulk(self._client, actions)

    async def delete(self, collection_name: str, ids: list[str]) -> None:
        from elasticsearch.helpers import bulk
        actions = [{"_op_type": "delete", "_index": collection_name, "_id": id_} for id_ in ids]
        bulk(self._client, actions, raise_on_error=False)

    async def search(self, collection_name: str, query_vector: list[float], top_k: int = 10,
                     filter_: Optional[dict] = None, score_threshold: float = 0.0) -> list[SearchResult]:
        knn = {"field": "embedding", "query_vector": query_vector, "k": top_k, "num_candidates": top_k * 2}
        if filter_ and "knowledge_base_id" in filter_:
            knn["filter"] = {"term": {"knowledge_base_id": filter_["knowledge_base_id"]}}
        body = {"knn": knn, "size": top_k, "_source": ["knowledge_id", "knowledge_base_id", "content", "metadata"]}
        resp = self._client.search(index=collection_name, body=body)
        results = []
        for hit in resp["hits"]["hits"]:
            score = hit.get("_score", 0.0)
            if score >= score_threshold:
                src = hit["_source"]
                results.append(SearchResult(
                    chunk_id=hit["_id"],
                    knowledge_id=src.get("knowledge_id", ""),
                    knowledge_base_id=src.get("knowledge_base_id", ""),
                    content=src.get("content", ""),
                    score=score,
                    metadata=src.get("metadata", {}),
                ))
        return results

    async def count(self, collection_name: str) -> int:
        resp = self._client.count(index=collection_name)
        return resp.get("count", 0)

    async def close(self) -> None:
        self._client.close()
