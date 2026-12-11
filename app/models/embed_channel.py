"""Embed (web widget) channel model."""
from __future__ import annotations
from sqlalchemy import Column, String, BigInteger, Boolean, Text, JSON, ForeignKey
from app.models.base import db, TimestampMixin

class EmbedChannel(TimestampMixin, db.Model):
    __tablename__ = "embed_channels"
    id = Column(String(36), primary_key=True)
    tenant_id = Column(BigInteger, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    agent_id = Column(String(36), nullable=True)
    allowed_origins = Column(JSON, default=list)
    publish_token_hash = Column(String(64), nullable=False, default="")
    config = Column(JSON, default=dict)
    status = Column(String(20), default="active")
