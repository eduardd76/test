"""User model."""
from __future__ import annotations
from sqlalchemy import Column, String, Boolean, BigInteger
from app.models.base import db, TimestampMixin


class User(TimestampMixin, db.Model):
    __tablename__ = "users"

    id = Column(String(36), primary_key=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    nickname = Column(String(128), nullable=False, default="")
    password_hash = Column(String(255), nullable=False, default="")
    avatar = Column(String(512), default="")
    is_system_admin = Column(Boolean, default=False, nullable=False)
    status = Column(String(20), default="active", nullable=False)
    last_login_at = Column(db.DateTime(timezone=True), nullable=True)
    oidc_sub = Column(String(255), unique=True, nullable=True)

    def to_dict(self, include_email: bool = False) -> dict:
        d = {
            "id": self.id, "nickname": self.nickname,
            "avatar": self.avatar, "is_system_admin": self.is_system_admin,
            "status": self.status, "created_at": str(self.created_at),
        }
        if include_email:
            d["email"] = self.email
        return d
