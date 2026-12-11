"""Knowledge (document) model."""
from __future__ import annotations
from sqlalchemy import Column, String, BigInteger, Integer, Text, JSON, ForeignKey, Enum as SAEnum
from app.models.base import db, TimestampMixin


class Knowledge(TimestampMixin, db.Model):
    __tablename__ = "knowledge"
    id = Column(String(36), primary_key=True)
    knowledge_base_id = Column(String(36), ForeignKey("knowledge_bases.id", ondelete="CASCADE"), nullable=False, index=True)
    tenant_id = Column(BigInteger, nullable=False, index=True)
    name = Column(String(512), nullable=False)
    type = Column(String(20), default="file")  # file | url | manual
    source = Column(Text, default="")
    file_path = Column(Text, default="")
    file_size = Column(BigInteger, default=0)
    mime_type = Column(String(128), default="")
    content = Column(Text, default="")
    summary = Column(Text, default="")
    status = Column(String(20), default="pending")  # pending | processing | completed | failed
    error_message = Column(Text, default="")
    chunk_count = Column(Integer, default=0)
    folder = Column(String(512), default="")
    tags = Column(JSON, default=list)
    metadata_ = Column("metadata", JSON, default=dict)


class KnowledgeSpan(TimestampMixin, db.Model):
    __tablename__ = "knowledge_spans"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    knowledge_id = Column(String(36), ForeignKey("knowledge.id", ondelete="CASCADE"), nullable=False, index=True)
    stage = Column(String(50), nullable=False)
    status = Column(String(20), default="pending")
    error = Column(Text, default="")
    started_at = Column(db.DateTime(timezone=True), nullable=True)
    finished_at = Column(db.DateTime(timezone=True), nullable=True)
