"""MCP service, tool approval, OAuth, and endpoint models."""
from __future__ import annotations
from sqlalchemy import Column, String, BigInteger, Boolean, Text, JSON, ForeignKey
from app.models.base import db, TimestampMixin

class MCPService(TimestampMixin, db.Model):
    __tablename__ = "mcp_services"
    id = Column(String(36), primary_key=True)
    tenant_id = Column(BigInteger, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, default="")
    url = Column(String(512), nullable=False)
    transport = Column(String(20), default="sse")
    tools = Column(JSON, default=list)
    config = Column(JSON, default=dict)
    status = Column(String(20), default="active")

class MCPToolApproval(TimestampMixin, db.Model):
    __tablename__ = "mcp_tool_approvals"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    mcp_service_id = Column(String(36), ForeignKey("mcp_services.id", ondelete="CASCADE"), nullable=False, index=True)
    tool_name = Column(String(255), nullable=False)
    is_approved = Column(Boolean, default=False)
    approved_by = Column(String(36), nullable=True)

class MCPOAuth(TimestampMixin, db.Model):
    __tablename__ = "mcp_oauth"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    mcp_service_id = Column(String(36), ForeignKey("mcp_services.id", ondelete="CASCADE"), nullable=False, index=True)
    tenant_id = Column(BigInteger, nullable=False)
    provider = Column(String(50), nullable=False)
    encrypted_token = Column(Text, default="")
    extra = Column(JSON, default=dict)

class MCPEndpoint(TimestampMixin, db.Model):
    __tablename__ = "mcp_endpoints"
    id = Column(String(36), primary_key=True)
    tenant_id = Column(BigInteger, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, default="")
    bearer_token_hash = Column(String(64), nullable=False)
    encrypted_bearer_token = Column(Text, default="")
    agent_id = Column(String(36), nullable=True)
    tools = Column(JSON, default=list)
    status = Column(String(20), default="active")
