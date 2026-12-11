"""
Vector store retriever abstraction layer.

Mirrors internal/application/repository/retriever/* in the Go backend.
Supports: pgvector, Milvus, Qdrant, Weaviate, Elasticsearch (v7/v8),
OpenSearch, TencentVectorDB, and SQLite (lite mode).
"""

from app.repositories.retriever.base import VectorStoreRetriever, SearchResult
from app.repositories.retriever.factory import create_retriever

__all__ = ["VectorStoreRetriever", "SearchResult", "create_retriever"]
