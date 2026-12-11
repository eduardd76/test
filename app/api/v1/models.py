"""Model configuration routes."""
from flask import Blueprint, request, jsonify, g
from app.middleware.auth import auth_required
from app.middleware.rbac import require_role
from app.models.base import db
from app.models.model import ModelConfig, ModelCredential
import uuid

models_bp = Blueprint("models", __name__)

@models_bp.route("/models", methods=["GET"])
@auth_required
def list_models():
    items = db.session.query(ModelConfig).filter_by(tenant_id=g.current_tenant_id).all()
    return jsonify([{
        "id": m.id, "name": m.name, "provider": m.provider,
        "model_name": m.model_name, "model_type": m.model_type,
        "enabled": m.enabled, "is_default": m.is_default,
    } for m in items])

@models_bp.route("/models", methods=["POST"])
@auth_required
@require_role("admin")
def create_model():
    data = request.get_json()
    model = ModelConfig(
        id=str(uuid.uuid4()), tenant_id=g.current_tenant_id,
        name=data["name"], provider=data["provider"],
        model_name=data["model_name"], model_type=data["model_type"],
        base_url=data.get("base_url", ""), config=data.get("config", {}),
    )
    db.session.add(model)
    if data.get("api_key"):
        from app.config.settings import get_settings
        from app.utils.crypto import derive_key, encrypt
        s = get_settings()
        enc = encrypt(data["api_key"], derive_key(s.auth.system_aes_key)) if s.auth.system_aes_key else ""
        cred = ModelCredential(model_id=model.id, tenant_id=g.current_tenant_id, encrypted_api_key=enc)
        db.session.add(cred)
    db.session.commit()
    return jsonify({"id": model.id, "name": model.name}), 201
