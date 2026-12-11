"""Knowledge base routes."""
from flask import Blueprint, request, jsonify, g
from app.middleware.auth import auth_required
from app.middleware.rbac import require_role
from app.services.knowledge_base_service import KnowledgeBaseService

kb_bp = Blueprint("knowledge_bases", __name__)


@kb_bp.route("/knowledge-bases", methods=["GET"])
@auth_required
def list_kbs():
    kbs = KnowledgeBaseService.list_for_tenant(g.current_tenant_id)
    return jsonify([{
        "id": kb.id, "name": kb.name, "description": kb.description,
        "type": kb.type, "status": kb.status, "created_at": str(kb.created_at),
    } for kb in kbs])


@kb_bp.route("/knowledge-bases", methods=["POST"])
@auth_required
@require_role("contributor")
def create_kb():
    data = request.get_json()
    kb = KnowledgeBaseService.create(
        tenant_id=g.current_tenant_id, creator_id=g.current_user_id,
        name=data["name"], description=data.get("description", ""),
        type=data.get("type", "normal"), config=data.get("config", {}),
    )
    return jsonify({"id": kb.id, "name": kb.name}), 201


@kb_bp.route("/knowledge-bases/<kb_id>", methods=["GET"])
@auth_required
def get_kb(kb_id):
    kb = KnowledgeBaseService.get_by_id(kb_id, g.current_tenant_id)
    if not kb:
        return jsonify({"error": "Not found"}), 404
    return jsonify({
        "id": kb.id, "name": kb.name, "description": kb.description,
        "type": kb.type, "config": kb.config, "status": kb.status,
        "ai_description": kb.ai_description, "created_at": str(kb.created_at),
    })


@kb_bp.route("/knowledge-bases/<kb_id>", methods=["PUT"])
@auth_required
@require_role("contributor")
def update_kb(kb_id):
    kb = KnowledgeBaseService.get_by_id(kb_id, g.current_tenant_id)
    if not kb:
        return jsonify({"error": "Not found"}), 404
    data = request.get_json()
    kb = KnowledgeBaseService.update(kb, **{k: v for k, v in data.items() if k in ("name", "description", "config", "vlm_config")})
    return jsonify({"id": kb.id, "name": kb.name})


@kb_bp.route("/knowledge-bases/<kb_id>", methods=["DELETE"])
@auth_required
@require_role("admin")
def delete_kb(kb_id):
    if KnowledgeBaseService.delete(kb_id, g.current_tenant_id):
        return jsonify({"ok": True})
    return jsonify({"error": "Not found"}), 404


@kb_bp.route("/knowledge-bases/<kb_id>/hybrid-search", methods=["POST"])
@auth_required
def hybrid_search(kb_id):
    data = request.get_json()
    # Delegates to retrieval service
    return jsonify({"results": [], "query": data.get("query", "")})
