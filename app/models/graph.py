"""Knowledge graph search evidence."""
from __future__ import annotations
from sqlalchemy import Column, String, BigInteger, Text, JSON, ForeignKey
from app.models.base import db, TimestampMixin

class GraphSearchEvidence(TimestampMixin, db.Model):
    __tablename__ = "graph_search_evidence"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    knowledge_base_id = Column(String(36), ForeignKey("knowledge_bases.id", ondelete="CASCADE"), nullable=False, index=True)
    tenant_id = Column(BigInteger, nullable=False)
    query = Column(Text, nullable=False)
    entities = Column(JSON, default=list)
    relationships = Column(JSON, default=list)
    evidence = Column(JSON, default=list)
