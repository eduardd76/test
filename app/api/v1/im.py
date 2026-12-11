"""im routes – stub for full implementation."""
from flask import Blueprint, jsonify, g, request
from app.middleware.auth import auth_required

im_bp = Blueprint("im", __name__)

@im_bp.route("/im", methods=["GET"])
@auth_required
def list_im():
    return jsonify({"items": [], "message": "Not yet implemented"})
