"""Storage backend configuration per tenant."""
from __future__ import annotations
from sqlalchemy import Column, String, BigInteger, Boolean, JSON, ForeignKey
from app.models.base import db, TimestampMixin

class StorageBackend(TimestampMixin, db.Model):
    __tablename__ = "storage_backends"
    id = Column(String(36), primary_key=True)
    tenant_id = Column(BigInteger, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    type = Column(String(30), nullable=False)
    config = Column(JSON, default=dict)
    is_default = Column(Boolean, default=True)
