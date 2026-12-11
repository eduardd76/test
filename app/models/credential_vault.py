"""Per-user credential vault."""
from __future__ import annotations
from sqlalchemy import Column, String, BigInteger, Text, JSON, ForeignKey
from app.models.base import db, TimestampMixin

class CredentialVaultEntry(TimestampMixin, db.Model):
    __tablename__ = "credential_vault_entries"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    tenant_id = Column(BigInteger, nullable=False, index=True)
    user_id = Column(String(36), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    encrypted_value = Column(Text, default="")
