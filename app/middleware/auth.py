"""JWT and API-key authentication middleware."""
from __future__ import annotations

import functools
from typing import Optional

from flask import g, request, jsonify, current_app
import jwt as pyjwt

from app.config.settings import get_settings
from app.models.base import db
from app.models.tenant import TenantAPIKey, TenantMember
from app.models.user import User
from app.utils.crypto import hash_api_key


def _decode_jwt(token: str) -> Optional[dict]:
    try:
        settings = get_settings()
        return pyjwt.decode(token, settings.auth.jwt_secret, algorithms=["HS256"])
    except pyjwt.PyJWTError:
        return None


def _resolve_api_key(key: str) -> Optional[TenantAPIKey]:
    h = hash_api_key(key)
    return db.session.query(TenantAPIKey).filter_by(key_hash=h, status="active").first()


def _set_context_from_jwt(payload: dict) -> None:
    g.current_user_id = payload.get("sub") or payload.get("user_id")
    g.current_tenant_id = payload.get("tenant_id")
    g.auth_method = "jwt"
    g.is_system_admin = payload.get("is_system_admin", False)
    # Resolve role from membership
    if g.current_tenant_id and g.current_user_id:
        member = db.session.query(TenantMember).filter_by(
            tenant_id=g.current_tenant_id, user_id=g.current_user_id
        ).first()
        g.current_role = member.role if member else "viewer"
    else:
        g.current_role = "viewer"


def _set_context_from_api_key(api_key: TenantAPIKey) -> None:
    g.current_user_id = f"apikey:{api_key.id}"
    g.current_tenant_id = api_key.tenant_id
    g.auth_method = "api_key"
    g.api_key = api_key
    g.current_role = "admin"  # API keys act as admin within their scope
    g.is_system_admin = api_key.is_platform_key


def auth_required(f):
    """Decorator: require JWT or API-key authentication."""
    @functools.wraps(f)
    def wrapper(*args, **kwargs):
        # Try JWT
        auth_header = request.headers.get("Authorization", "")
        if auth_header.startswith("Bearer "):
            payload = _decode_jwt(auth_header[7:])
            if payload:
                _set_context_from_jwt(payload)
                return f(*args, **kwargs)

        # Try API key
        api_key_header = request.headers.get("X-API-Key", "")
        if api_key_header:
            api_key = _resolve_api_key(api_key_header)
            if api_key:
                _set_context_from_api_key(api_key)
                return f(*args, **kwargs)

        return jsonify({"error": "Authentication required"}), 401
    return wrapper


def api_key_auth(f):
    """Decorator: require API-key authentication only."""
    @functools.wraps(f)
    def wrapper(*args, **kwargs):
        api_key_header = request.headers.get("X-API-Key", "")
        if not api_key_header:
            return jsonify({"error": "API key required"}), 401
        api_key = _resolve_api_key(api_key_header)
        if not api_key:
            return jsonify({"error": "Invalid API key"}), 401
        _set_context_from_api_key(api_key)
        return f(*args, **kwargs)
    return wrapper


def optional_auth(f):
    """Decorator: resolve auth if present but don't require it."""
    @functools.wraps(f)
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        if auth_header.startswith("Bearer "):
            payload = _decode_jwt(auth_header[7:])
            if payload:
                _set_context_from_jwt(payload)
        api_key_header = request.headers.get("X-API-Key", "")
        if api_key_header and not getattr(g, "current_user_id", None):
            api_key = _resolve_api_key(api_key_header)
            if api_key:
                _set_context_from_api_key(api_key)
        return f(*args, **kwargs)
    return wrapper
