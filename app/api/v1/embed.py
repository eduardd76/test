"""embed routes – stub for full implementation."""
from flask import Blueprint, jsonify, g, request
from app.middleware.auth import auth_required

embed_bp = Blueprint("embed", __name__)

@embed_bp.route("/embed", methods=["GET"])
@auth_required
def list_embed():
    return jsonify({"items": [], "message": "Not yet implemented"})
