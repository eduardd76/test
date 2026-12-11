"""Session service."""
from __future__ import annotations
import uuid
from typing import Optional
from app.models.base import db
from app.models.session import Session

class SessionService:
    @staticmethod
    def create(tenant_id: int, user_id: str, **kwargs) -> Session:
        s = Session(id=str(uuid.uuid4()), tenant_id=tenant_id, user_id=user_id, **kwargs)
        db.session.add(s)
        db.session.commit()
        return s

    @staticmethod
    def get(session_id: str, user_id: str | None = None) -> Optional[Session]:
        q = db.session.query(Session).filter_by(id=session_id)
        if user_id:
            q = q.filter_by(user_id=user_id)
        return q.first()

    @staticmethod
    def list_for_user(tenant_id: int, user_id: str, page: int = 1, per_page: int = 20) -> dict:
        q = db.session.query(Session).filter_by(tenant_id=tenant_id, user_id=user_id).order_by(Session.updated_at.desc())
        total = q.count()
        items = q.offset((page - 1) * per_page).limit(per_page).all()
        return {"total": total, "items": items, "page": page, "per_page": per_page}

    @staticmethod
    def delete(session_id: str, user_id: str) -> bool:
        s = db.session.query(Session).filter_by(id=session_id, user_id=user_id).first()
        if not s:
            return False
        db.session.delete(s)
        db.session.commit()
        return True
