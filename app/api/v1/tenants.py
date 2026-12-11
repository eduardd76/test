"""Tenant routes."""
from flask import Blueprint, request, jsonify, g
from app.middleware.auth import auth_required
from app.middleware.rbac import require_role
from app.services.tenant_service import TenantService

tenants_bp = Blueprint("tenants", __name__)


@tenants_bp.route("/tenants", methods=["GET"])
@auth_required
def list_tenants():
    tenants = TenantService.list_for_user(g.current_user_id)
    return jsonify([{"id": t.id, "name": t.name, "description": t.description} for t in tenants])


@tenants_bp.route("/tenants", methods=["POST"])
@auth_required
def create_tenant():
    data = request.get_json()
    tenant = TenantService.create(data["name"], g.current_user_id)
    return jsonify({"id": tenant.id, "name": tenant.name}), 201


@tenants_bp.route("/tenants/current", methods=["GET"])
@auth_required
def get_current():
    tenant = TenantService.get_by_id(g.current_tenant_id)
    if not tenant:
        return jsonify({"error": "Tenant not found"}), 404
    return jsonify({"id": tenant.id, "name": tenant.name, "description": tenant.description, "settings": tenant.settings})


@tenants_bp.route("/tenants/<int:tenant_id>/api-keys", methods=["POST"])
@auth_required
@require_role("owner")
def create_api_key(tenant_id):
    data = request.get_json()
    result = TenantService.create_api_key(tenant_id, data["name"], data.get("capabilities"), data.get("knowledge_base_ids"))
    return jsonify(result), 201
