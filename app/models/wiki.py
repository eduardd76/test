"""Wiki page, folder, revision and issue models."""
from __future__ import annotations
from sqlalchemy import Column, String, BigInteger, Integer, Boolean, Text, JSON, ForeignKey
from app.models.base import db, TimestampMixin

class WikiPage(TimestampMixin, db.Model):
    __tablename__ = "wiki_pages"
    id = Column(String(36), primary_key=True)
    knowledge_base_id = Column(String(36), ForeignKey("knowledge_bases.id", ondelete="CASCADE"), nullable=False, index=True)
    tenant_id = Column(BigInteger, nullable=False, index=True)
    slug = Column(String(512), nullable=False)
    title = Column(String(512), nullable=False)
    content = Column(Text, default="")
    folder_id = Column(String(36), nullable=True)
    sort_order = Column(Integer, default=0)
    is_index = Column(Boolean, default=False)
    metadata_ = Column("metadata", JSON, default=dict)

class WikiFolder(TimestampMixin, db.Model):
    __tablename__ = "wiki_folders"
    id = Column(String(36), primary_key=True)
    knowledge_base_id = Column(String(36), ForeignKey("knowledge_bases.id", ondelete="CASCADE"), nullable=False, index=True)
    tenant_id = Column(BigInteger, nullable=False)
    name = Column(String(255), nullable=False)
    parent_id = Column(String(36), nullable=True)
    sort_order = Column(Integer, default=0)

class WikiRevision(TimestampMixin, db.Model):
    __tablename__ = "wiki_revisions"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    page_id = Column(String(36), ForeignKey("wiki_pages.id", ondelete="CASCADE"), nullable=False, index=True)
    content = Column(Text, nullable=False)
    editor_id = Column(String(36), nullable=False)
    revision_number = Column(Integer, nullable=False)
    summary = Column(String(512), default="")

class WikiIssue(TimestampMixin, db.Model):
    __tablename__ = "wiki_issues"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    knowledge_base_id = Column(String(36), ForeignKey("knowledge_bases.id", ondelete="CASCADE"), nullable=False, index=True)
    tenant_id = Column(BigInteger, nullable=False)
    type = Column(String(50), nullable=False)
    description = Column(Text, default="")
    page_slug = Column(String(512), nullable=True)
    status = Column(String(20), default="open")
