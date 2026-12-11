"""Chunk and chunk revision models."""
from __future__ import annotations
from sqlalchemy import Column, String, BigInteger, Integer, Float, Text, JSON, ForeignKey
from app.models.base import db, TimestampMixin


class Chunk(TimestampMixin, db.Model):
    __tablename__ = "chunks"
    id = Column(String(36), primary_key=True)
    knowledge_id = Column(String(36), ForeignKey("knowledge.id", ondelete="CASCADE"), nullable=False, index=True)
    knowledge_base_id = Column(String(36), ForeignKey("knowledge_bases.id", ondelete="CASCADE"), nullable=False, index=True)
    tenant_id = Column(BigInteger, nullable=False, index=True)
    content = Column(Text, nullable=False)
    token_count = Column(Integer, default=0)
    index = Column(Integer, default=0)
    enabled = Column(db.Boolean, default=True)
    metadata_ = Column("metadata", JSON, default=dict)
    generated_questions = Column(JSON, default=list)
    embedding_vector = Column(JSON, nullable=True)  # stored in vector DB; kept here for portability


class ChunkRevision(TimestampMixin, db.Model):
    __tablename__ = "chunk_revisions"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    chunk_id = Column(String(36), ForeignKey("chunks.id", ondelete="CASCADE"), nullable=False, index=True)
    content = Column(Text, nullable=False)
    editor_id = Column(String(36), nullable=False)
    revision_number = Column(Integer, nullable=False)
