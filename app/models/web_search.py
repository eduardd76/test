"""Web search provider and credentials."""
from __future__ import annotations
from sqlalchemy import Column, String, BigInteger, Boolean, Text, JSON, ForeignKey
from app.models.base import db, TimestampMixin

class WebSearchProvider(TimestampMixin, db.Model):
    __tablename__ = "web_search_providers"
    id = Column(String(36), primary_key=True)
    tenant_id = Column(BigInteger, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    type = Column(String(50), nullable=False)
    config = Column(JSON, default=dict)
    is_default = Column(Boolean, default=False)
    status = Column(String(20), default="active")

class WebSearchCredential(TimestampMixin, db.Model):
    __tablename__ = "web_search_credentials"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    provider_id = Column(String(36), ForeignKey("web_search_providers.id", ondelete="CASCADE"), nullable=False)
    tenant_id = Column(BigInteger, nullable=False)
    encrypted_api_key = Column(Text, default="")
