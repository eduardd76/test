"""Long-term memory models."""
from __future__ import annotations
from sqlalchemy import Column, String, BigInteger, Boolean, Integer, Float, Text, JSON, ForeignKey
from app.models.base import db, TimestampMixin

class MemorySettings(TimestampMixin, db.Model):
    __tablename__ = "memory_settings"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    tenant_id = Column(BigInteger, nullable=False, index=True)
    subject_id = Column(String(36), nullable=False, index=True)
    enabled = Column(Boolean, default=True)
    auto_capture = Column(Boolean, default=True)
    config = Column(JSON, default=dict)

class MemoryItem(TimestampMixin, db.Model):
    __tablename__ = "memory_items"
    id = Column(String(36), primary_key=True)
    tenant_id = Column(BigInteger, nullable=False, index=True)
    subject_id = Column(String(36), nullable=False, index=True)
    topic_id = Column(String(36), nullable=True)
    content = Column(Text, nullable=False)
    source = Column(String(50), default="auto")
    status = Column(String(20), default="pending")  # pending | confirmed | rejected
    confidence = Column(Float, default=0.0)
    metadata_ = Column("metadata", JSON, default=dict)

class MemoryTopic(TimestampMixin, db.Model):
    __tablename__ = "memory_topics"
    id = Column(String(36), primary_key=True)
    tenant_id = Column(BigInteger, nullable=False, index=True)
    subject_id = Column(String(36), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, default="")

class MemoryDocument(TimestampMixin, db.Model):
    __tablename__ = "memory_documents"
    id = Column(String(36), primary_key=True)
    tenant_id = Column(BigInteger, nullable=False, index=True)
    subject_id = Column(String(36), nullable=False, index=True)
    title = Column(String(512), nullable=False)
    content = Column(Text, default="")
    source = Column(String(255), default="")
