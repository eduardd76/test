"""Flask request-context helpers mirroring Go's context-based tenant/user resolution."""
from __future__ import annotations

from typing import Optional

from flask import g, request


def get_current_user_id() -> Optional[str]:
    return getattr(g, "current_user_id", None)


def get_current_tenant_id() -> Optional[int]:
    return getattr(g, "current_tenant_id", None)


def get_language() -> str:
    return request.headers.get("Accept-Language", "en-US").split(",")[0]


def get_request_id() -> str:
    return getattr(g, "request_id", "")
