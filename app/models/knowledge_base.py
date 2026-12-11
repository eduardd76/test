"""Knowledge base models."""
from __future__ import annotations
from sqlalchemy import Column, String, BigInteger, Integer, Boolean, Text, JSON, ForeignKey
from app.models.base import db, TimestampMixin


class KnowledgeBaseConfig(db.Model):
    """Embedded config stored as JSON in the KB row; also usable standalone."""
    __abstract__ = True


class KnowledgeBase(TimestampMixin, db.Model):
    __tablename__ = "knowledge_bases"
    id = Column(String(36), primary_key=True)
    tenant_id = Column(BigInteger, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    creator_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(Text, default="")
    avatar = Column(String(512), default="")
    type = Column(String(20), default="normal")  # normal | faq | wiki
    is_pinned = Column(Boolean, default=False)
    config = Column(JSON, default=dict)  # chunk_size, chunk_overlap, split_markers, ...
    vlm_config = Column(JSON, nullable=True)
    embedding_model_id = Column(String(255), default="")
    vector_store_id = Column(String(255), default="")
    status = Column(String(20), default="active")
    ai_description = Column(Text, default="")
