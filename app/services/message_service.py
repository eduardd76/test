"""Message service."""
from __future__ import annotations
from app.models.base import db
from app.models.message import Message

class MessageService:
    @staticmethod
    def list_for_session(session_id: str, limit: int = 50, before_id: str | None = None) -> list[Message]:
        q = db.session.query(Message).filter_by(session_id=session_id)
        if before_id:
            ref = db.session.query(Message).get(before_id)
            if ref:
                q = q.filter(Message.created_at < ref.created_at)
        return q.order_by(Message.created_at.asc()).limit(limit).all()

    @staticmethod
    def delete(message_id: str, session_id: str) -> bool:
        m = db.session.query(Message).filter_by(id=message_id, session_id=session_id).first()
        if not m:
            return False
        db.session.delete(m)
        db.session.commit()
        return True
