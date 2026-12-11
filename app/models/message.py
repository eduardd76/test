"""Message and message suggestion models."""
from __future__ import annotations
from sqlalchemy import Column, String, BigInteger, Integer, Float, Boolean, Text, JSON, ForeignKey
from app.models.base import db, TimestampMixin


class Message(TimestampMixin, db.Model):
    __tablename__ = "messages"
    id = Column(String(36), primary_key=True)
    session_id = Column(String(36), ForeignKey("sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    tenant_id = Column(BigInteger, nullable=False, index=True)
    role = Column(String(20), nullable=False)  # user | assistant | system
    content = Column(Text, default="")
    model_id = Column(String(255), nullable=True)
    tokens_used = Column(Integer, default=0)
    latency_ms = Column(Integer, default=0)
    citations = Column(JSON, default=list)
    attachments = Column(JSON, default=list)
    artifacts = Column(JSON, default=list)
    tool_calls = Column(JSON, default=list)
    feedback = Column(JSON, nullable=True)
    parent_id = Column(String(36), nullable=True)
    metadata_ = Column("metadata", JSON, default=dict)


class MessageSuggestion(TimestampMixin, db.Model):
    __tablename__ = "message_suggestions"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    session_id = Column(String(36), ForeignKey("sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    message_id = Column(String(36), ForeignKey("messages.id", ondelete="CASCADE"), nullable=False)
    suggestions = Column(JSON, default=list)
