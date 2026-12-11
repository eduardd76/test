"""files routes – stub for full implementation."""
from flask import Blueprint, jsonify, g, request
from app.middleware.auth import auth_required

files_bp = Blueprint("files", __name__)

@files_bp.route("/files", methods=["GET"])
@auth_required
def list_files():
    return jsonify({"items": [], "message": "Not yet implemented"})
