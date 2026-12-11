"""FAQ entry model for FAQ-type knowledge bases."""
from __future__ import annotations
from sqlalchemy import Column, String, BigInteger, Boolean, Text, JSON, ForeignKey, Integer
from app.models.base import db, TimestampMixin

class FAQEntry(TimestampMixin, db.Model):
    __tablename__ = "faq_entries"
    id = Column(String(36), primary_key=True)
    knowledge_base_id = Column(String(36), ForeignKey("knowledge_bases.id", ondelete="CASCADE"), nullable=False, index=True)
    tenant_id = Column(BigInteger, nullable=False, index=True)
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)
    similar_questions = Column(JSON, default=list)
    tags = Column(JSON, default=list)
    is_enabled = Column(Boolean, default=True)
    is_recommended = Column(Boolean, default=False)
    sort_order = Column(Integer, default=0)
    metadata_ = Column("metadata", JSON, default=dict)
