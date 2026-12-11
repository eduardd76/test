"""Long-term memory service stub."""
from __future__ import annotations
from app.models.base import db
from app.models.memory import MemoryItem

class MemoryService:
    async def recall(self, tenant_id: int, user_id: str, query: str, limit: int = 5) -> list[MemoryItem]:
        return db.session.query(MemoryItem).filter_by(
            tenant_id=tenant_id, subject_id=user_id, status="confirmed"
        ).limit(limit).all()
