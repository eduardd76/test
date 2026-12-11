"""Session routes."""
from flask import Blueprint, request, jsonify, g
from app.middleware.auth import auth_required
from app.services.session_service import SessionService

sessions_bp = Blueprint("sessions", __name__)

@sessions_bp.route("/sessions", methods=["GET"])
@auth_required
def list_sessions():
    page = request.args.get("page", 1, type=int)
    result = SessionService.list_for_user(g.current_tenant_id, g.current_user_id, page)
    return jsonify({"total": result["total"], "page": result["page"],
                    "items": [{"id": s.id, "title": s.title, "agent_id": s.agent_id,
                               "updated_at": str(s.updated_at)} for s in result["items"]]})

@sessions_bp.route("/sessions", methods=["POST"])
@auth_required
def create_session():
    data = request.get_json() or {}
    s = SessionService.create(g.current_tenant_id, g.current_user_id, **{
        k: v for k, v in data.items() if k in ("title", "agent_id", "knowledge_base_ids", "config")
    })
    return jsonify({"id": s.id, "title": s.title}), 201

@sessions_bp.route("/sessions/<session_id>", methods=["DELETE"])
@auth_required
def delete_session(session_id):
    if SessionService.delete(session_id, g.current_user_id):
        return jsonify({"ok": True})
    return jsonify({"error": "Not found"}), 404
