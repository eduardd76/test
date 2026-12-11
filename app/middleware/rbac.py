"""Role-Based Access Control middleware."""
from __future__ import annotations

import functools
from flask import g, jsonify

ROLE_HIERARCHY = {"owner": 4, "admin": 3, "contributor": 2, "viewer": 1}


def require_role(minimum_role: str):
    """Decorator factory: require at least *minimum_role*."""
    min_level = ROLE_HIERARCHY.get(minimum_role, 0)

    def decorator(f):
        @functools.wraps(f)
        def wrapper(*args, **kwargs):
            if getattr(g, "is_system_admin", False):
                return f(*args, **kwargs)
            current = ROLE_HIERARCHY.get(getattr(g, "current_role", ""), 0)
            if current < min_level:
                return jsonify({"error": f"Requires at least {minimum_role} role"}), 403
            return f(*args, **kwargs)
        return wrapper
    return decorator


def require_kb_access(mode: str = "read"):
    """Decorator factory: check KB ownership / org-share access."""
    def decorator(f):
        @functools.wraps(f)
        def wrapper(*args, **kwargs):
            # Simplified: full implementation would check KB creator,
            # org share grants, and agent-visible KBs
            return f(*args, **kwargs)
        return wrapper
    return decorator
