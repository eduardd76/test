"""wiki routes – stub for full implementation."""
from flask import Blueprint, jsonify, g, request
from app.middleware.auth import auth_required

wiki_bp = Blueprint("wiki", __name__)

@wiki_bp.route("/wiki", methods=["GET"])
@auth_required
def list_wiki():
    return jsonify({"items": [], "message": "Not yet implemented"})
