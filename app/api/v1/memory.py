"""memory routes – stub for full implementation."""
from flask import Blueprint, jsonify, g, request
from app.middleware.auth import auth_required

memory_bp = Blueprint("memory", __name__)

@memory_bp.route("/memory", methods=["GET"])
@auth_required
def list_memory():
    return jsonify({"items": [], "message": "Not yet implemented"})
