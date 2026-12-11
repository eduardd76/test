"""Knowledge (document) routes."""
from flask import Blueprint, request, jsonify, g
from app.middleware.auth import auth_required
from app.middleware.rbac import require_role
from app.services.knowledge_service import KnowledgeService

knowledge_bp = Blueprint("knowledge", __name__)


@knowledge_bp.route("/knowledge-bases/<kb_id>/knowledge", methods=["GET"])
@auth_required
def list_knowledge(kb_id):
    items = KnowledgeService.list_for_kb(kb_id, g.current_tenant_id)
    return jsonify([{
        "id": k.id, "name": k.name, "type": k.type, "status": k.status,
        "file_size": k.file_size, "chunk_count": k.chunk_count,
        "created_at": str(k.created_at),
    } for k in items])


@knowledge_bp.route("/knowledge-bases/<kb_id>/knowledge/file", methods=["POST"])
@auth_required
@require_role("contributor")
def upload_file(kb_id):
    if "file" not in request.files:
        return jsonify({"error": "No file provided"}), 400
    f = request.files["file"]
    knowledge = KnowledgeService.create(
        knowledge_base_id=kb_id, tenant_id=g.current_tenant_id,
        name=f.filename, type_="file", mime_type=f.content_type,
    )
    # TODO: trigger async document processing pipeline
    return jsonify({"id": knowledge.id, "name": knowledge.name, "status": knowledge.status}), 201


@knowledge_bp.route("/knowledge-bases/<kb_id>/knowledge/url", methods=["POST"])
@auth_required
@require_role("contributor")
def create_from_url(kb_id):
    data = request.get_json()
    knowledge = KnowledgeService.create(
        knowledge_base_id=kb_id, tenant_id=g.current_tenant_id,
        name=data.get("name", data["url"]), type_="url", source=data["url"],
    )
    return jsonify({"id": knowledge.id, "status": knowledge.status}), 201


@knowledge_bp.route("/knowledge-bases/<kb_id>/knowledge/manual", methods=["POST"])
@auth_required
@require_role("contributor")
def create_manual(kb_id):
    data = request.get_json()
    knowledge = KnowledgeService.create(
        knowledge_base_id=kb_id, tenant_id=g.current_tenant_id,
        name=data["name"], type_="manual", content=data.get("content", ""),
    )
    return jsonify({"id": knowledge.id}), 201


@knowledge_bp.route("/knowledge/<knowledge_id>", methods=["GET"])
@auth_required
def get_knowledge(knowledge_id):
    k = KnowledgeService.get_by_id(knowledge_id)
    if not k:
        return jsonify({"error": "Not found"}), 404
    return jsonify({
        "id": k.id, "name": k.name, "type": k.type, "status": k.status,
        "summary": k.summary, "content": k.content[:5000] if k.content else "",
        "chunk_count": k.chunk_count, "created_at": str(k.created_at),
    })


@knowledge_bp.route("/knowledge/<knowledge_id>", methods=["DELETE"])
@auth_required
@require_role("contributor")
def delete_knowledge(knowledge_id):
    from app.models.base import db
    from app.models.knowledge import Knowledge
    k = db.session.query(Knowledge).get(knowledge_id)
    if not k:
        return jsonify({"error": "Not found"}), 404
    db.session.delete(k)
    db.session.commit()
    return jsonify({"ok": True})
