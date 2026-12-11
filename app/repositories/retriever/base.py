"""Abstract base class for vector store retrievers."""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Optional


@dataclass
class SearchResult:
    chunk_id: str
    knowledge_id: str
    knowledge_base_id: str
    content: str
    score: float
    metadata: dict = field(default_factory=dict)


class VectorStoreRetriever(ABC):
    """Interface that every vector DB backend must implement."""

    @abstractmethod
    async def create_collection(self, collection_name: str, dimension: int, **kwargs) -> None:
        """Create a vector collection / index."""

    @abstractmethod
    async def drop_collection(self, collection_name: str) -> None:
        """Drop a vector collection / index."""

    @abstractmethod
    async def upsert(
        self,
        collection_name: str,
        ids: list[str],
        vectors: list[list[float]],
        payloads: list[dict],
    ) -> None:
        """Insert or update vectors with associated metadata payloads."""

    @abstractmethod
    async def delete(self, collection_name: str, ids: list[str]) -> None:
        """Delete vectors by their IDs."""

    @abstractmethod
    async def search(
        self,
        collection_name: str,
        query_vector: list[float],
        top_k: int = 10,
        filter_: Optional[dict] = None,
        score_threshold: float = 0.0,
    ) -> list[SearchResult]:
        """Perform similarity search and return ranked results."""

    @abstractmethod
    async def count(self, collection_name: str) -> int:
        """Return the number of vectors in a collection."""

    async def close(self) -> None:
        """Release resources (override when needed)."""
