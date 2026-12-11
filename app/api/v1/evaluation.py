"""evaluation routes – stub for full implementation."""
from flask import Blueprint, jsonify, g, request
from app.middleware.auth import auth_required

evaluation_bp = Blueprint("evaluation", __name__)

@evaluation_bp.route("/evaluation", methods=["GET"])
@auth_required
def list_evaluation():
    return jsonify({"items": [], "message": "Not yet implemented"})
