"""Tenant (workspace), membership, API keys, invitations."""
from __future__ import annotations
from sqlalchemy import Column, String, Boolean, BigInteger, Integer, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from app.models.base import db, TimestampMixin


class Tenant(TimestampMixin, db.Model):
    __tablename__ = "tenants"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, default="")
    avatar = Column(String(512), default="")
    status = Column(String(20), default="active", nullable=False)
    storage_quota = Column(BigInteger, default=0)
    settings = Column(JSON, default=dict)
    members = relationship("TenantMember", back_populates="tenant", cascade="all, delete-orphan")


class TenantMember(TimestampMixin, db.Model):
    __tablename__ = "tenant_members"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    tenant_id = Column(BigInteger, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    role = Column(String(20), default="viewer", nullable=False)  # owner | admin | contributor | viewer
    tenant = relationship("Tenant", back_populates="members")


class TenantAPIKey(TimestampMixin, db.Model):
    __tablename__ = "tenant_api_keys"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    tenant_id = Column(BigInteger, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    key_hash = Column(String(64), unique=True, nullable=False)
    key_prefix = Column(String(10), nullable=False, default="")
    encrypted_key = Column(Text, nullable=False, default="")
    capabilities = Column(JSON, default=list)
    knowledge_base_ids = Column(JSON, default=list)
    is_platform_key = Column(Boolean, default=False)
    status = Column(String(20), default="active", nullable=False)


class TenantInvitation(TimestampMixin, db.Model):
    __tablename__ = "tenant_invitations"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    tenant_id = Column(BigInteger, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False)
    email = Column(String(255), nullable=False)
    role = Column(String(20), default="viewer", nullable=False)
    token = Column(String(255), unique=True, nullable=False)
    status = Column(String(20), default="pending", nullable=False)
    invited_by = Column(String(36), nullable=False)
    expires_at = Column(db.DateTime(timezone=True), nullable=False)
