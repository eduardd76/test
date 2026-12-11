"""Embedding service."""
from __future__ import annotations
from typing import Optional
import httpx
from app.models.base import db
from app.models.model import ModelConfig, ModelCredential

class EmbeddingService:
    async def embed_query(self, text: str, tenant_id: int | None = None) -> list[float]:
        return (await self.embed_texts([text], tenant_id))[0]

    async def embed_texts(self, texts: list[str], tenant_id: int | None = None) -> list[list[float]]:
        config = self._resolve(tenant_id)
        if not config:
            raise ValueError("No embedding model configured")
        api_key = self._get_key(config)
        base_url = config.base_url or "https://api.openai.com/v1"
        async with httpx.AsyncClient(timeout=60) as client:
            resp = await client.post(
                f"{base_url}/embeddings",
                headers={"Authorization": f"Bearer {api_key}"},
                json={"model": config.model_name, "input": texts},
            )
            resp.raise_for_status()
            data = resp.json()
            return [d["embedding"] for d in sorted(data["data"], key=lambda x: x["index"])]

    def _resolve(self, tenant_id: int | None) -> Optional[ModelConfig]:
        q = db.session.query(ModelConfig).filter_by(model_type="embedding", enabled=True)
        if tenant_id:
            q = q.filter_by(tenant_id=tenant_id)
        return q.filter_by(is_default=True).first() or q.first()

    def _get_key(self, config: ModelConfig) -> str:
        cred = db.session.query(ModelCredential).filter_by(model_id=config.id).first()
        if cred and cred.encrypted_api_key:
            from app.config.settings import get_settings
            s = get_settings()
            if s.auth.system_aes_key:
                from app.utils.crypto import derive_key, decrypt
                return decrypt(cred.encrypted_api_key, derive_key(s.auth.system_aes_key))
        return ""
