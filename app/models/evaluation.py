"""Evaluation dataset and run models."""
from __future__ import annotations
from sqlalchemy import Column, String, BigInteger, Integer, Float, Text, JSON, ForeignKey
from app.models.base import db, TimestampMixin

class EvaluationDataset(TimestampMixin, db.Model):
    __tablename__ = "evaluation_datasets"
    id = Column(String(36), primary_key=True)
    tenant_id = Column(BigInteger, nullable=False, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, default="")
    items = Column(JSON, default=list)

class EvaluationRun(TimestampMixin, db.Model):
    __tablename__ = "evaluation_runs"
    id = Column(String(36), primary_key=True)
    dataset_id = Column(String(36), ForeignKey("evaluation_datasets.id", ondelete="CASCADE"), nullable=False)
    tenant_id = Column(BigInteger, nullable=False, index=True)
    agent_id = Column(String(36), nullable=True)
    status = Column(String(20), default="running")
    results = Column(JSON, default=list)
    summary = Column(JSON, default=dict)
