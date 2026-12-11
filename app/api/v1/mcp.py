"""mcp routes – stub for full implementation."""
from flask import Blueprint, jsonify, g, request
from app.middleware.auth import auth_required

mcp_bp = Blueprint("mcp", __name__)

@mcp_bp.route("/mcp", methods=["GET"])
@auth_required
def list_mcp():
    return jsonify({"items": [], "message": "Not yet implemented"})
