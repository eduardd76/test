"""Message routes."""
from flask import Blueprint, request, jsonify, g
from app.middleware.auth import auth_required
from app.services.message_service import MessageService

messages_bp = Blueprint("messages", __name__)

@messages_bp.route("/messages/<session_id>/load", methods=["GET"])
@auth_required
def load_messages(session_id):
    limit = request.args.get("limit", 50, type=int)
    msgs = MessageService.list_for_session(session_id, limit)
    return jsonify([{
        "id": m.id, "role": m.role, "content": m.content,
        "citations": m.citations, "created_at": str(m.created_at),
    } for m in msgs])

@messages_bp.route("/messages/<session_id>/<message_id>", methods=["DELETE"])
@auth_required
def delete_message(session_id, message_id):
    if MessageService.delete(message_id, session_id):
        return jsonify({"ok": True})
    return jsonify({"error": "Not found"}), 404
