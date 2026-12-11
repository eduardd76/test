"""Sandbox, skill and skill catalog models."""
from __future__ import annotations
from sqlalchemy import Column, String, BigInteger, Boolean, Text, JSON, ForeignKey
from app.models.base import db, TimestampMixin

class SandboxConfig(TimestampMixin, db.Model):
    __tablename__ = "sandbox_configs"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    tenant_id = Column(BigInteger, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    type = Column(String(30), default="docker")
    config = Column(JSON, default=dict)

class SandboxSkill(TimestampMixin, db.Model):
    __tablename__ = "sandbox_skills"
    id = Column(String(36), primary_key=True)
    tenant_id = Column(BigInteger, nullable=False, index=True)
    catalog_entry_id = Column(String(36), nullable=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, default="")
    config = Column(JSON, default=dict)
    status = Column(String(20), default="installed")

class SkillCatalogEntry(TimestampMixin, db.Model):
    __tablename__ = "skill_catalog_entries"
    id = Column(String(36), primary_key=True)
    tenant_id = Column(BigInteger, nullable=False, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, default="")
    source = Column(String(255), default="")
    version = Column(String(50), default="")
    files = Column(JSON, default=dict)
    config = Column(JSON, default=dict)
