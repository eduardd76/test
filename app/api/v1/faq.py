"""faq routes – stub for full implementation."""
from flask import Blueprint, jsonify, g, request
from app.middleware.auth import auth_required

faq_bp = Blueprint("faq", __name__)

@faq_bp.route("/faq", methods=["GET"])
@auth_required
def list_faq():
    return jsonify({"items": [], "message": "Not yet implemented"})
