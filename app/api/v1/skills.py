"""skills routes – stub for full implementation."""
from flask import Blueprint, jsonify, g, request
from app.middleware.auth import auth_required

skills_bp = Blueprint("skills", __name__)

@skills_bp.route("/skills", methods=["GET"])
@auth_required
def list_skills():
    return jsonify({"items": [], "message": "Not yet implemented"})
