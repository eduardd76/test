"""Knowledge base service."""
from __future__ import annotations
import uuid
from typing import Optional
from app.models.base import db
from app.models.knowledge_base import KnowledgeBase

class KnowledgeBaseService:
    @staticmethod
    def create(tenant_id: int, creator_id: str, name: str, **kwargs) -> KnowledgeBase:
        kb = KnowledgeBase(id=str(uuid.uuid4()), tenant_id=tenant_id, creator_id=creator_id, name=name, **kwargs)
        db.session.add(kb)
        db.session.commit()
        return kb

    @staticmethod
    def get_by_id(kb_id: str, tenant_id: int | None = None) -> Optional[KnowledgeBase]:
        q = db.session.query(KnowledgeBase).filter_by(id=kb_id)
        if tenant_id:
            q = q.filter_by(tenant_id=tenant_id)
        return q.first()

    @staticmethod
    def list_for_tenant(tenant_id: int) -> list[KnowledgeBase]:
        return db.session.query(KnowledgeBase).filter_by(tenant_id=tenant_id, status="active").all()

    @staticmethod
    def update(kb: KnowledgeBase, **kwargs) -> KnowledgeBase:
        for k, v in kwargs.items():
            if hasattr(kb, k):
                setattr(kb, k, v)
        db.session.commit()
        return kb

    @staticmethod
    def delete(kb_id: str, tenant_id: int) -> bool:
        kb = db.session.query(KnowledgeBase).filter_by(id=kb_id, tenant_id=tenant_id).first()
        if not kb:
            return False
        kb.status = "deleted"
        db.session.commit()
        return True
