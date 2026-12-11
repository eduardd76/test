"""Audit log model."""
from __future__ import annotations
from sqlalchemy import Column, String, BigInteger, Text, JSON
from app.models.base import db, TimestampMixin

class AuditLog(TimestampMixin, db.Model):
    __tablename__ = "audit_logs"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    tenant_id = Column(BigInteger, nullable=False, index=True)
    user_id = Column(String(36), nullable=True, index=True)
    action = Column(String(100), nullable=False, index=True)
    resource_type = Column(String(50), nullable=False)
    resource_id = Column(String(36), nullable=True)
    details = Column(JSON, default=dict)
    ip_address = Column(String(45), default="")
