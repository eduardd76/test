"""Tenant (workspace) service."""
from __future__ import annotations
import uuid
from typing import Optional
from app.models.base import db
from app.models.tenant import Tenant, TenantMember, TenantAPIKey, TenantInvitation
from app.utils.crypto import generate_api_key, hash_api_key, encrypt
from app.config.settings import get_settings

class TenantService:
    @staticmethod
    def create(name: str, creator_id: str, **kwargs) -> Tenant:
        tenant = Tenant(name=name, **kwargs)
        db.session.add(tenant)
        db.session.flush()
        member = TenantMember(tenant_id=tenant.id, user_id=creator_id, role="owner")
        db.session.add(member)
        db.session.commit()
        return tenant

    @staticmethod
    def get_by_id(tenant_id: int) -> Optional[Tenant]:
        return db.session.query(Tenant).get(tenant_id)

    @staticmethod
    def list_for_user(user_id: str) -> list[Tenant]:
        member_ids = db.session.query(TenantMember.tenant_id).filter_by(user_id=user_id)
        return db.session.query(Tenant).filter(Tenant.id.in_(member_ids)).all()

    @staticmethod
    def create_api_key(tenant_id: int, name: str, capabilities: list | None = None, kb_ids: list | None = None) -> dict:
        raw_key = generate_api_key()
        key_hash = hash_api_key(raw_key)
        settings = get_settings()
        enc_key = ""
        if settings.auth.system_aes_key:
            from app.utils.crypto import derive_key
            aes = derive_key(settings.auth.system_aes_key)
            enc_key = encrypt(raw_key, aes)
        api_key = TenantAPIKey(
            tenant_id=tenant_id, name=name, key_hash=key_hash,
            key_prefix=raw_key[:8], encrypted_key=enc_key,
            capabilities=capabilities or [], knowledge_base_ids=kb_ids or [],
        )
        db.session.add(api_key)
        db.session.commit()
        return {"id": api_key.id, "key": raw_key, "prefix": api_key.key_prefix}
