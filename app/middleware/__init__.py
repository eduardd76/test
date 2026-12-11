"""Flask middleware – authentication, RBAC, request tracking, error handling."""

from app.middleware.auth import auth_required, api_key_auth, optional_auth
from app.middleware.rbac import require_role, require_kb_access
from app.middleware.request_id import request_id_middleware
from app.middleware.error_handler import register_error_handlers

__all__ = [
    "auth_required", "api_key_auth", "optional_auth",
    "require_role", "require_kb_access",
    "request_id_middleware", "register_error_handlers",
]
