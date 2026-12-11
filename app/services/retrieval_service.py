"""Retrieval service – searches across vector stores."""
from __future__ import annotations
from app.repositories.retriever.base import VectorStoreRetriever, SearchResult
from app.repositories.retriever.factory import create_retriever

class RetrievalService:
    def __init__(self, retriever: VectorStoreRetriever | None = None):
        self._retriever = retriever or create_retriever()

    async def search(self, query_vector: list[float], knowledge_base_ids: list[str],
                     tenant_id: int, top_k: int = 30, score_threshold: float = 0.0) -> list[SearchResult]:
        all_results: list[SearchResult] = []
        for kb_id in knowledge_base_ids:
            collection = f"kb_{kb_id.replace('-', '_')}"
            results = await self._retriever.search(
                collection_name=collection, query_vector=query_vector,
                top_k=top_k, filter_={"knowledge_base_id": kb_id},
                score_threshold=score_threshold,
            )
            all_results.extend(results)
        all_results.sort(key=lambda r: r.score, reverse=True)
        return all_results[:top_k]
