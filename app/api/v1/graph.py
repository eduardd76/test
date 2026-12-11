"""graph routes – stub for full implementation."""
from flask import Blueprint, jsonify, g, request
from app.middleware.auth import auth_required

graph_bp = Blueprint("graph", __name__)

@graph_bp.route("/graph", methods=["GET"])
@auth_required
def list_graph():
    return jsonify({"items": [], "message": "Not yet implemented"})
