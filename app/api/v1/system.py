"""system routes – stub for full implementation."""
from flask import Blueprint, jsonify, g, request
from app.middleware.auth import auth_required

system_bp = Blueprint("system", __name__)

@system_bp.route("/system", methods=["GET"])
@auth_required
def list_system():
    return jsonify({"items": [], "message": "Not yet implemented"})
