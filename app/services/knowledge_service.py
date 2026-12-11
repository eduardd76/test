"""Knowledge (document) service."""
from __future__ import annotations
import uuid
from typing import Optional
from app.models.base import db
from app.models.knowledge import Knowledge, KnowledgeSpan

class KnowledgeService:
    @staticmethod
    def create(knowledge_base_id: str, tenant_id: int, name: str, type_: str = "file", **kwargs) -> Knowledge:
        k = Knowledge(id=str(uuid.uuid4()), knowledge_base_id=knowledge_base_id, tenant_id=tenant_id, name=name, type=type_, **kwargs)
        db.session.add(k)
        db.session.commit()
        return k

    @staticmethod
    def get_by_id(knowledge_id: str) -> Optional[Knowledge]:
        return db.session.query(Knowledge).get(knowledge_id)

    @staticmethod
    def list_for_kb(knowledge_base_id: str, tenant_id: int) -> list[Knowledge]:
        return db.session.query(Knowledge).filter_by(knowledge_base_id=knowledge_base_id, tenant_id=tenant_id).all()

    @staticmethod
    def update_status(knowledge_id: str, status: str, error: str = "") -> None:
        k = db.session.query(Knowledge).get(knowledge_id)
        if k:
            k.status = status
            k.error_message = error
            db.session.commit()
