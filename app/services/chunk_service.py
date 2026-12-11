"""Chunk service."""
from __future__ import annotations
import uuid
from typing import Optional
from app.models.base import db
from app.models.chunk import Chunk, ChunkRevision

class ChunkService:
    @staticmethod
    def create_chunks(knowledge_id: str, knowledge_base_id: str, tenant_id: int, chunks: list[dict]) -> list[Chunk]:
        result = []
        for i, c in enumerate(chunks):
            chunk = Chunk(
                id=str(uuid.uuid4()), knowledge_id=knowledge_id,
                knowledge_base_id=knowledge_base_id, tenant_id=tenant_id,
                content=c["content"], index=i, token_count=c.get("token_count", 0),
            )
            db.session.add(chunk)
            result.append(chunk)
        db.session.commit()
        return result

    @staticmethod
    def get_by_id(chunk_id: str) -> Optional[Chunk]:
        return db.session.query(Chunk).get(chunk_id)

    @staticmethod
    def list_for_knowledge(knowledge_id: str) -> list[Chunk]:
        return db.session.query(Chunk).filter_by(knowledge_id=knowledge_id).order_by(Chunk.index).all()

    @staticmethod
    def update(chunk: Chunk, content: str, editor_id: str) -> Chunk:
        rev = ChunkRevision(
            chunk_id=chunk.id, content=chunk.content,
            editor_id=editor_id,
            revision_number=db.session.query(ChunkRevision).filter_by(chunk_id=chunk.id).count() + 1,
        )
        db.session.add(rev)
        chunk.content = content
        db.session.commit()
        return chunk
