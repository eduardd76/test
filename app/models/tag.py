"""Knowledge tag model."""
from __future__ import annotations
from sqlalchemy import Column, String, BigInteger, ForeignKey
from app.models.base import db, TimestampMixin

class KnowledgeTag(TimestampMixin, db.Model):
    __tablename__ = "knowledge_tags"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    knowledge_base_id = Column(String(36), ForeignKey("knowledge_bases.id", ondelete="CASCADE"), nullable=False, index=True)
    tenant_id = Column(BigInteger, nullable=False)
    name = Column(String(128), nullable=False)
    color = Column(String(20), default="")
