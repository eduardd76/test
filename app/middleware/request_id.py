"""Assign a unique request ID to every request."""
from __future__ import annotations

import uuid
from flask import g, request


def request_id_middleware(app):
    @app.before_request
    def _set_request_id():
        g.request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))

    @app.after_request
    def _add_request_id(response):
        response.headers["X-Request-ID"] = getattr(g, "request_id", "")
        return response
