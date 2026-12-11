"""Custom agent, agent prompts and agent grants."""
from __future__ import annotations
from sqlalchemy import Column, String, BigInteger, Boolean, Text, JSON, ForeignKey, Integer
from app.models.base import db, TimestampMixin

class CustomAgent(TimestampMixin, db.Model):
    __tablename__ = "custom_agents"
    id = Column(String(36), primary_key=True)
    tenant_id = Column(BigInteger, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    creator_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(Text, default="")
    avatar = Column(String(512), default="")
    type = Column(String(30), default="rag")  # rag | agent | hybrid | custom
    is_builtin = Column(Boolean, default=False)
    system_prompt = Column(Text, default="")
    knowledge_base_ids = Column(JSON, default=list)
    model_id = Column(String(255), default="")
    tools = Column(JSON, default=list)
    mcp_service_ids = Column(JSON, default=list)
    config = Column(JSON, default=dict)
    placeholders = Column(JSON, default=list)
    suggested_questions = Column(JSON, default=list)
    welcome_message = Column(Text, default="")
    max_rounds = Column(Integer, default=5)
    status = Column(String(20), default="active")

class AgentPrompt(TimestampMixin, db.Model):
    __tablename__ = "agent_prompts"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    agent_id = Column(String(36), ForeignKey("custom_agents.id", ondelete="CASCADE"), nullable=False, index=True)
    tenant_id = Column(BigInteger, nullable=False)
    prompt_type = Column(String(30), nullable=False)
    content = Column(Text, default="")

class AgentGrant(TimestampMixin, db.Model):
    __tablename__ = "agent_grants"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    agent_id = Column(String(36), ForeignKey("custom_agents.id", ondelete="CASCADE"), nullable=False, index=True)
    tenant_id = Column(BigInteger, nullable=False)
    grantee_id = Column(String(36), nullable=False)
    permission = Column(String(20), default="use")
