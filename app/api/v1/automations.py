"""automations routes – stub for full implementation."""
from flask import Blueprint, jsonify, g, request
from app.middleware.auth import auth_required

automations_bp = Blueprint("automations", __name__)

@automations_bp.route("/automations", methods=["GET"])
@auth_required
def list_automations():
    return jsonify({"items": [], "message": "Not yet implemented"})
