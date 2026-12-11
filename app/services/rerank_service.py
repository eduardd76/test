"""Reranking service."""
from __future__ import annotations
from app.repositories.retriever.base import SearchResult

class RerankService:
    async def rerank(self, query: str, contexts: list[SearchResult],
                     top_k: int = 10, threshold: float = 0.0, tenant_id: int | None = None) -> list[SearchResult]:
        # Default: pass-through. When a rerank model is configured, call it.
        return contexts[:top_k]
