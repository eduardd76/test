"""Authentication and authorization service."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Optional

import bcrypt
import jwt as pyjwt

from app.config.settings import get_settings
from app.models.base import db
from app.models.user import User
from app.models.tenant import Tenant, TenantMember
from app.utils.crypto import generate_api_key, hash_api_key
import uuid


class AuthService:
    @staticmethod
    def register(email: str, password: str, nickname: str = "") -> tuple[User, Tenant]:
        settings = get_settings()
        if not settings.auth.enable_registration:
            raise ValueError("Registration is disabled")
        existing = db.session.query(User).filter_by(email=email).first()
        if existing:
            raise ValueError("Email already registered")

        user_id = str(uuid.uuid4())
        pw_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
        user = User(id=user_id, email=email, nickname=nickname or email.split("@")[0], password_hash=pw_hash)
        db.session.add(user)

        # Auto-create a default tenant/workspace
        tenant = Tenant(name=f"{user.nickname}'s Workspace")
        db.session.add(tenant)
        db.session.flush()

        member = TenantMember(tenant_id=tenant.id, user_id=user.id, role="owner")
        db.session.add(member)

        # Bootstrap system admin if configured
        bootstrap_email = settings.auth.__class__.__bases__  # placeholder
        db.session.commit()
        return user, tenant

    @staticmethod
    def login(email: str, password: str) -> Optional[dict]:
        user = db.session.query(User).filter_by(email=email, status="active").first()
        if not user or not bcrypt.checkpw(password.encode(), user.password_hash.encode()):
            return None
        user.last_login_at = datetime.now(timezone.utc)
        db.session.commit()

        # Pick first tenant membership
        member = db.session.query(TenantMember).filter_by(user_id=user.id).first()
        tenant_id = member.tenant_id if member else None

        settings = get_settings()
        payload = {
            "sub": user.id, "email": user.email,
            "tenant_id": tenant_id,
            "is_system_admin": user.is_system_admin,
            "exp": datetime.now(timezone.utc) + timedelta(hours=settings.auth.jwt_expires_hours),
        }
        token = pyjwt.encode(payload, settings.auth.jwt_secret, algorithm="HS256")
        return {
            "token": token, "user": user.to_dict(include_email=True),
            "tenant_id": tenant_id,
        }

    @staticmethod
    def switch_tenant(user_id: str, tenant_id: int) -> Optional[str]:
        member = db.session.query(TenantMember).filter_by(
            user_id=user_id, tenant_id=tenant_id
        ).first()
        if not member:
            return None
        user = db.session.query(User).get(user_id)
        settings = get_settings()
        payload = {
            "sub": user.id, "email": user.email,
            "tenant_id": tenant_id,
            "is_system_admin": user.is_system_admin,
            "exp": datetime.now(timezone.utc) + timedelta(hours=settings.auth.jwt_expires_hours),
        }
        return pyjwt.encode(payload, settings.auth.jwt_secret, algorithm="HS256")
