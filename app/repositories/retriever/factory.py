"""Factory that returns the configured vector store retriever."""
from __future__ import annotations

from app.config.settings import get_settings, VectorStoreSettings
from app.repositories.retriever.base import VectorStoreRetriever


def create_retriever(settings: VectorStoreSettings | None = None) -> VectorStoreRetriever:
    settings = settings or get_settings().vector_store
    store_type = settings.type.lower()

    if store_type == "pgvector":
        from app.repositories.retriever.pgvector_retriever import PgvectorRetriever
        return PgvectorRetriever(settings)
    elif store_type == "milvus":
        from app.repositories.retriever.milvus_retriever import MilvusRetriever
        return MilvusRetriever(settings)
    elif store_type == "qdrant":
        from app.repositories.retriever.qdrant_retriever import QdrantRetriever
        return QdrantRetriever(settings)
    elif store_type == "weaviate":
        from app.repositories.retriever.weaviate_retriever import WeaviateRetriever
        return WeaviateRetriever(settings)
    elif store_type in ("elasticsearch", "es"):
        from app.repositories.retriever.elasticsearch_retriever import ElasticsearchRetriever
        return ElasticsearchRetriever(settings)
    elif store_type == "opensearch":
        from app.repositories.retriever.opensearch_retriever import OpenSearchRetriever
        return OpenSearchRetriever(settings)
    elif store_type == "tencent_vectordb":
        from app.repositories.retriever.tencent_vdb_retriever import TencentVDBRetriever
        return TencentVDBRetriever(settings)
    elif store_type == "sqlite":
        from app.repositories.retriever.sqlite_retriever import SQLiteRetriever
        return SQLiteRetriever(settings)
    else:
        raise ValueError(f"Unsupported vector store type: {store_type}")
