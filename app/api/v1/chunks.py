"""Chunk routes."""
from flask import Blueprint, request, jsonify, g
from app.middleware.auth import auth_required
from app.services.chunk_service import ChunkService

chunks_bp = Blueprint("chunks", __name__)

@chunks_bp.route("/chunks/<knowledge_id>", methods=["GET"])
@auth_required
def list_chunks(knowledge_id):
    chunks = ChunkService.list_for_knowledge(knowledge_id)
    return jsonify([{"id": c.id, "content": c.content, "index": c.index, "enabled": c.enabled} for c in chunks])

@chunks_bp.route("/chunks/<knowledge_id>/<chunk_id>", methods=["PUT"])
@auth_required
def update_chunk(knowledge_id, chunk_id):
    chunk = ChunkService.get_by_id(chunk_id)
    if not chunk:
        return jsonify({"error": "Not found"}), 404
    data = request.get_json()
    chunk = ChunkService.update(chunk, data["content"], g.current_user_id)
    return jsonify({"id": chunk.id, "content": chunk.content})

@chunks_bp.route("/chunks/<knowledge_id>/<chunk_id>", methods=["DELETE"])
@auth_required
def delete_chunk(knowledge_id, chunk_id):
    from app.models.base import db
    from app.models.chunk import Chunk
    c = db.session.query(Chunk).get(chunk_id)
    if c:
        db.session.delete(c)
        db.session.commit()
    return jsonify({"ok": True})
