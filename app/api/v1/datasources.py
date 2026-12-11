"""datasources routes – stub for full implementation."""
from flask import Blueprint, jsonify, g, request
from app.middleware.auth import auth_required

datasources_bp = Blueprint("datasources", __name__)

@datasources_bp.route("/datasources", methods=["GET"])
@auth_required
def list_datasources():
    return jsonify({"items": [], "message": "Not yet implemented"})
