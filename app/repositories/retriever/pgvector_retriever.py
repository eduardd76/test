"""pgvector retriever using SQLAlchemy + pgvector extension."""
from __future__ import annotations
from typing import Optional
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from app.repositories.retriever.base import VectorStoreRetriever, SearchResult
from app.config.settings import VectorStoreSettings


class PgvectorRetriever(VectorStoreRetriever):
    def __init__(self, settings: VectorStoreSettings):
        dsn = settings.pgvector_dsn or settings.__class__.__bases__[0]  # fallback to main DB
        self._dsn = dsn

    async def create_collection(self, collection_name: str, dimension: int, **kwargs) -> None:
        from app.models.base import db
        db.session.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        db.session.execute(text(f"""
            CREATE TABLE IF NOT EXISTS {collection_name} (
                id TEXT PRIMARY KEY,
                knowledge_id TEXT NOT NULL,
                knowledge_base_id TEXT NOT NULL,
                content TEXT NOT NULL,
                metadata JSONB DEFAULT '{{}}',
                embedding vector({dimension})
            )
        """))
        db.session.execute(text(f"""
            CREATE INDEX IF NOT EXISTS idx_{collection_name}_embedding
            ON {collection_name} USING hnsw (embedding vector_cosine_ops)
        """))
        db.session.commit()

    async def drop_collection(self, collection_name: str) -> None:
        from app.models.base import db
        db.session.execute(text(f"DROP TABLE IF EXISTS {collection_name}"))
        db.session.commit()

    async def upsert(self, collection_name: str, ids: list[str], vectors: list[list[float]], payloads: list[dict]) -> None:
        from app.models.base import db
        for id_, vec, payload in zip(ids, vectors, payloads):
            db.session.execute(text(f"""
                INSERT INTO {collection_name} (id, knowledge_id, knowledge_base_id, content, metadata, embedding)
                VALUES (:id, :kid, :kbid, :content, :meta, :embedding)
                ON CONFLICT (id) DO UPDATE SET
                    content = EXCLUDED.content,
                    metadata = EXCLUDED.metadata,
                    embedding = EXCLUDED.embedding
            """), {
                "id": id_, "kid": payload.get("knowledge_id", ""),
                "kbid": payload.get("knowledge_base_id", ""),
                "content": payload.get("content", ""),
                "meta": str(payload.get("metadata", {})),
                "embedding": str(vec),
            })
        db.session.commit()

    async def delete(self, collection_name: str, ids: list[str]) -> None:
        from app.models.base import db
        db.session.execute(text(f"DELETE FROM {collection_name} WHERE id = ANY(:ids)"), {"ids": ids})
        db.session.commit()

    async def search(self, collection_name: str, query_vector: list[float], top_k: int = 10,
                     filter_: Optional[dict] = None, score_threshold: float = 0.0) -> list[SearchResult]:
        from app.models.base import db
        where_clause = ""
        params: dict = {"vec": str(query_vector), "k": top_k}
        if filter_ and "knowledge_base_id" in filter_:
            where_clause = "WHERE knowledge_base_id = :kbid"
            params["kbid"] = filter_["knowledge_base_id"]
        rows = db.session.execute(text(f"""
            SELECT id, knowledge_id, knowledge_base_id, content, metadata,
                   1 - (embedding <=> :vec::vector) AS score
            FROM {collection_name}
            {where_clause}
            ORDER BY embedding <=> :vec::vector
            LIMIT :k
        """), params).fetchall()
        return [
            SearchResult(
                chunk_id=r.id, knowledge_id=r.knowledge_id,
                knowledge_base_id=r.knowledge_base_id,
                content=r.content, score=float(r.score),
                metadata=r.metadata or {},
            )
            for r in rows if float(r.score) >= score_threshold
        ]

    async def count(self, collection_name: str) -> int:
        from app.models.base import db
        row = db.session.execute(text(f"SELECT COUNT(*) FROM {collection_name}")).scalar()
        return row or 0
