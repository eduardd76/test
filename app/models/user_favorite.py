"""User resource favorites (starred items)."""
from __future__ import annotations
from sqlalchemy import Column, String, BigInteger, ForeignKey
from app.models.base import db, TimestampMixin

class UserResourceFavorite(TimestampMixin, db.Model):
    __tablename__ = "user_resource_favorites"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    tenant_id = Column(BigInteger, nullable=False, index=True)
    user_id = Column(String(36), nullable=False, index=True)
    resource_type = Column(String(50), nullable=False)  # kb | agent | session
    resource_id = Column(String(36), nullable=False)
