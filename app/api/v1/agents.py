"""Agent routes."""
from flask import Blueprint, request, jsonify, g
from app.middleware.auth import auth_required
from app.middleware.rbac import require_role
from app.services.agent_service import AgentService

agents_bp = Blueprint("agents", __name__)

@agents_bp.route("/agents", methods=["GET"])
@auth_required
def list_agents():
    agents = AgentService.list_for_tenant(g.current_tenant_id)
    return jsonify([{
        "id": a.id, "name": a.name, "description": a.description,
        "type": a.type, "is_builtin": a.is_builtin,
    } for a in agents])

@agents_bp.route("/agents", methods=["POST"])
@auth_required
@require_role("contributor")
def create_agent():
    data = request.get_json()
    agent = AgentService.create(tenant_id=g.current_tenant_id, creator_id=g.current_user_id, **{
        k: v for k, v in data.items()
        if k in ("name", "description", "type", "system_prompt", "knowledge_base_ids", "model_id", "tools", "config")
    })
    return jsonify({"id": agent.id, "name": agent.name}), 201

@agents_bp.route("/agents/<agent_id>", methods=["GET"])
@auth_required
def get_agent(agent_id):
    a = AgentService.get(agent_id)
    if not a:
        return jsonify({"error": "Not found"}), 404
    return jsonify({
        "id": a.id, "name": a.name, "description": a.description,
        "type": a.type, "system_prompt": a.system_prompt,
        "knowledge_base_ids": a.knowledge_base_ids, "tools": a.tools,
    })
