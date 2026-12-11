"""Weaviate vector store retriever."""
from __future__ import annotations
from typing import Optional
from app.repositories.retriever.base import VectorStoreRetriever, SearchResult
from app.config.settings import VectorStoreSettings


class WeaviateRetriever(VectorStoreRetriever):
    def __init__(self, settings: VectorStoreSettings):
        import weaviate
        self._client = weaviate.connect_to_local(
            host=settings.weaviate_host,
            port=settings.weaviate_port,
            grpc_port=settings.weaviate_grpc_port,
            auth_credentials=weaviate.auth.AuthApiKey(settings.weaviate_api_key) if settings.weaviate_api_key else None,
        )

    async def create_collection(self, collection_name: str, dimension: int, **kwargs) -> None:
        if self._client.collections.exists(collection_name):
            return
        self._client.collections.create(name=collection_name)

    async def drop_collection(self, collection_name: str) -> None:
        self._client.collections.delete(collection_name)

    async def upsert(self, collection_name: str, ids: list[str], vectors: list[list[float]], payloads: list[dict]) -> None:
        collection = self._client.collections.get(collection_name)
        with collection.batch.dynamic() as batch:
            for id_, vec, payload in zip(ids, vectors, payloads):
                batch.add_object(properties=payload, vector=vec, uuid=id_)

    async def delete(self, collection_name: str, ids: list[str]) -> None:
        collection = self._client.collections.get(collection_name)
        for id_ in ids:
            collection.data.delete_by_id(id_)

    async def search(self, collection_name: str, query_vector: list[float], top_k: int = 10,
                     filter_: Optional[dict] = None, score_threshold: float = 0.0) -> list[SearchResult]:
        import weaviate.classes.query as wq
        collection = self._client.collections.get(collection_name)
        response = collection.query.near_vector(
            near_vector=query_vector, limit=top_k,
            return_metadata=wq.MetadataQuery(distance=True),
        )
        results = []
        for obj in response.objects:
            score = 1.0 - (obj.metadata.distance or 0.0)
            if score >= score_threshold:
                props = obj.properties or {}
                results.append(SearchResult(
                    chunk_id=str(obj.uuid),
                    knowledge_id=props.get("knowledge_id", ""),
                    knowledge_base_id=props.get("knowledge_base_id", ""),
                    content=props.get("content", ""),
                    score=score,
                    metadata=props.get("metadata", {}),
                ))
        return results

    async def count(self, collection_name: str) -> int:
        collection = self._client.collections.get(collection_name)
        result = collection.aggregate.over_all(total_count=True)
        return result.total_count or 0

    async def close(self) -> None:
        self._client.close()
