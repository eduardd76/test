"""Chat session model."""
from __future__ import annotations
from sqlalchemy import Column, String, BigInteger, Boolean, Text, JSON, ForeignKey
from app.models.base import db, TimestampMixin


class Session(TimestampMixin, db.Model):
    __tablename__ = "sessions"
    id = Column(String(36), primary_key=True)
    tenant_id = Column(BigInteger, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=True, index=True)
    title = Column(String(512), default="")
    agent_id = Column(String(36), nullable=True)
    source = Column(String(20), default="web")  # web | api | im | embed
    is_pinned = Column(Boolean, default=False)
    knowledge_base_ids = Column(JSON, default=list)
    config = Column(JSON, default=dict)
    last_request_state = Column(JSON, nullable=True)
