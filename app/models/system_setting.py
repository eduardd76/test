"""System settings KV store."""
from __future__ import annotations
from sqlalchemy import Column, String, BigInteger, Text
from app.models.base import db, TimestampMixin

class SystemSetting(TimestampMixin, db.Model):
    __tablename__ = "system_settings"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    tenant_id = Column(BigInteger, nullable=False, index=True)
    key = Column(String(255), nullable=False, index=True)
    value = Column(Text, default="")
