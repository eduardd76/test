"""LLM/Embedding model configuration and credentials."""
from __future__ import annotations
from sqlalchemy import Column, String, BigInteger, Boolean, Text, JSON, ForeignKey
from app.models.base import db, TimestampMixin

class ModelConfig(TimestampMixin, db.Model):
    __tablename__ = "model_configs"
    id = Column(String(36), primary_key=True)
    tenant_id = Column(BigInteger, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    provider = Column(String(50), nullable=False)  # openai | anthropic | ollama | azure | ...
    model_name = Column(String(255), nullable=False)
    model_type = Column(String(30), nullable=False)  # llm | embedding | rerank | vlm | asr
    base_url = Column(String(512), default="")
    is_default = Column(Boolean, default=False)
    enabled = Column(Boolean, default=True)
    config = Column(JSON, default=dict)  # temperature, max_tokens, etc.

class ModelCredential(TimestampMixin, db.Model):
    __tablename__ = "model_credentials"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    model_id = Column(String(36), ForeignKey("model_configs.id", ondelete="CASCADE"), nullable=False, index=True)
    tenant_id = Column(BigInteger, nullable=False)
    encrypted_api_key = Column(Text, default="")
    extra = Column(JSON, default=dict)
