"""Data source (auto-sync) models."""
from __future__ import annotations
from sqlalchemy import Column, String, BigInteger, Boolean, Text, JSON, ForeignKey
from app.models.base import db, TimestampMixin

class DataSource(TimestampMixin, db.Model):
    __tablename__ = "data_sources"
    id = Column(String(36), primary_key=True)
    tenant_id = Column(BigInteger, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    knowledge_base_id = Column(String(36), ForeignKey("knowledge_bases.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    type = Column(String(50), nullable=False)  # feishu_wiki | confluence | gitlab | notion | rss | ...
    config = Column(JSON, default=dict)
    sync_interval = Column(String(20), default="daily")
    status = Column(String(20), default="active")
    last_sync_at = Column(db.DateTime(timezone=True), nullable=True)
    last_sync_error = Column(Text, default="")

class DataSourceCredential(TimestampMixin, db.Model):
    __tablename__ = "data_source_credentials"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    data_source_id = Column(String(36), ForeignKey("data_sources.id", ondelete="CASCADE"), nullable=False, index=True)
    tenant_id = Column(BigInteger, nullable=False)
    encrypted_credentials = Column(Text, default="")
