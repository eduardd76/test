"""User service."""
from __future__ import annotations
import uuid
from typing import Optional
from app.models.base import db
from app.models.user import User

class UserService:
    @staticmethod
    def get_by_id(user_id: str) -> Optional[User]:
        return db.session.query(User).get(user_id)

    @staticmethod
    def get_by_email(email: str) -> Optional[User]:
        return db.session.query(User).filter_by(email=email).first()

    @staticmethod
    def update(user: User, **kwargs) -> User:
        for k, v in kwargs.items():
            if hasattr(user, k):
                setattr(user, k, v)
        db.session.commit()
        return user

    @staticmethod
    def list_system_admins(offset: int = 0, limit: int = 10) -> tuple[list[User], int]:
        q = db.session.query(User).filter_by(is_system_admin=True)
        total = q.count()
        users = q.offset(offset).limit(limit).all()
        return users, total
