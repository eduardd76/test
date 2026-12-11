"""Organization (cross-tenant sharing) model."""
from __future__ import annotations
from sqlalchemy import Column, String, BigInteger, Boolean, JSON
from app.models.base import db, TimestampMixin

class Organization(TimestampMixin, db.Model):
    __tablename__ = "organizations"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    tenant_ids = Column(JSON, default=list)
    settings = Column(JSON, default=dict)
