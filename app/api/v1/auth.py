"""Auth routes: register, login, logout, me, switch-tenant, OIDC."""
from flask import Blueprint, request, jsonify, g
from app.middleware.auth import auth_required
from app.services.auth_service import AuthService

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/auth/register", methods=["POST"])
def register():
    data = request.get_json()
    try:
        user, tenant = AuthService.register(data["email"], data["password"], data.get("nickname", ""))
        return jsonify({"user": user.to_dict(include_email=True), "tenant_id": tenant.id}), 201
    except ValueError as e:
        return jsonify({"error": str(e)}), 400


@auth_bp.route("/auth/login", methods=["POST"])
def login():
    data = request.get_json()
    result = AuthService.login(data["email"], data["password"])
    if not result:
        return jsonify({"error": "Invalid credentials"}), 401
    return jsonify(result)


@auth_bp.route("/auth/me", methods=["GET"])
@auth_required
def me():
    from app.services.user_service import UserService
    user = UserService.get_by_id(g.current_user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404
    return jsonify(user.to_dict(include_email=True))


@auth_bp.route("/auth/switch-tenant", methods=["POST"])
@auth_required
def switch_tenant():
    data = request.get_json()
    token = AuthService.switch_tenant(g.current_user_id, data["tenant_id"])
    if not token:
        return jsonify({"error": "Not a member of this tenant"}), 403
    return jsonify({"token": token})
