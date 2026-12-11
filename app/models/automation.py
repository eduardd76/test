"""Automation, runs, notifications and grants."""
from __future__ import annotations
from sqlalchemy import Column, String, BigInteger, Boolean, Integer, Text, JSON, ForeignKey
from app.models.base import db, TimestampMixin

class Automation(TimestampMixin, db.Model):
    __tablename__ = "automations"
    id = Column(String(36), primary_key=True)
    tenant_id = Column(BigInteger, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, default="")
    trigger = Column(JSON, nullable=False)
    agent_id = Column(String(36), nullable=True)
    model_id = Column(String(255), nullable=True)
    assistant_prompt = Column(Text, default="")
    status = Column(String(20), default="active")  # active | paused
    session_id = Column(String(36), nullable=True)

class AutomationRun(TimestampMixin, db.Model):
    __tablename__ = "automation_runs"
    id = Column(String(36), primary_key=True)
    automation_id = Column(String(36), ForeignKey("automations.id", ondelete="CASCADE"), nullable=False, index=True)
    tenant_id = Column(BigInteger, nullable=False)
    status = Column(String(20), default="running")
    started_at = Column(db.DateTime(timezone=True), nullable=True)
    finished_at = Column(db.DateTime(timezone=True), nullable=True)
    duration_ms = Column(Integer, default=0)
    result = Column(JSON, nullable=True)
    error = Column(Text, default="")

class AutomationGrant(TimestampMixin, db.Model):
    __tablename__ = "automation_grants"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    automation_id = Column(String(36), ForeignKey("automations.id", ondelete="CASCADE"), nullable=False, index=True)
    grantee_id = Column(String(36), nullable=False)
    permission = Column(String(20), default="run")

class Notification(TimestampMixin, db.Model):
    __tablename__ = "notifications"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    tenant_id = Column(BigInteger, nullable=False, index=True)
    user_id = Column(String(36), nullable=False, index=True)
    type = Column(String(50), nullable=False)
    title = Column(String(512), default="")
    body = Column(Text, default="")
    is_read = Column(Boolean, default=False)
    metadata_ = Column("metadata", JSON, default=dict)
