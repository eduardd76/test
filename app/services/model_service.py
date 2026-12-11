"""LLM model service – proxies to configured providers."""
from __future__ import annotations
from typing import AsyncIterator, Optional
import httpx
from app.models.base import db
from app.models.model import ModelConfig, ModelCredential
from app.utils.logger import get_logger

log = get_logger("model_service")

class ModelService:
    async def complete(self, messages: list[dict], model_id: str | None = None, tenant_id: int | None = None) -> dict:
        config = self._resolve_model(model_id, tenant_id, "llm")
        if not config:
            raise ValueError("No LLM model configured")
        return await self._call_openai_compat(config, messages, stream=False)

    async def stream(self, messages: list[dict], model_id: str | None = None, tenant_id: int | None = None) -> AsyncIterator[str]:
        config = self._resolve_model(model_id, tenant_id, "llm")
        if not config:
            raise ValueError("No LLM model configured")
        async for chunk in self._stream_openai_compat(config, messages):
            yield chunk

    def _resolve_model(self, model_id: str | None, tenant_id: int | None, model_type: str) -> Optional[ModelConfig]:
        if model_id:
            return db.session.query(ModelConfig).get(model_id)
        q = db.session.query(ModelConfig).filter_by(model_type=model_type, enabled=True)
        if tenant_id:
            q = q.filter_by(tenant_id=tenant_id)
        return q.filter_by(is_default=True).first() or q.first()

    async def _call_openai_compat(self, config: ModelConfig, messages: list[dict], stream: bool = False) -> dict:
        api_key = self._get_api_key(config)
        base_url = config.base_url or "https://api.openai.com/v1"
        async with httpx.AsyncClient(timeout=120) as client:
            resp = await client.post(
                f"{base_url}/chat/completions",
                headers={"Authorization": f"Bearer {api_key}"},
                json={"model": config.model_name, "messages": messages, "stream": False, **(config.config or {})},
            )
            resp.raise_for_status()
            data = resp.json()
            choice = data["choices"][0]
            return {"content": choice["message"]["content"], "usage": data.get("usage", {})}

    async def _stream_openai_compat(self, config: ModelConfig, messages: list[dict]) -> AsyncIterator[str]:
        api_key = self._get_api_key(config)
        base_url = config.base_url or "https://api.openai.com/v1"
        async with httpx.AsyncClient(timeout=120) as client:
            async with client.stream(
                "POST", f"{base_url}/chat/completions",
                headers={"Authorization": f"Bearer {api_key}"},
                json={"model": config.model_name, "messages": messages, "stream": True, **(config.config or {})},
            ) as resp:
                async for line in resp.aiter_lines():
                    if line.startswith("data: ") and line != "data: [DONE]":
                        import json
                        chunk = json.loads(line[6:])
                        delta = chunk.get("choices", [{}])[0].get("delta", {})
                        if "content" in delta:
                            yield delta["content"]

    def _get_api_key(self, config: ModelConfig) -> str:
        cred = db.session.query(ModelCredential).filter_by(model_id=config.id).first()
        if cred and cred.encrypted_api_key:
            from app.config.settings import get_settings
            settings = get_settings()
            if settings.auth.system_aes_key:
                from app.utils.crypto import derive_key, decrypt
                return decrypt(cred.encrypted_api_key, derive_key(settings.auth.system_aes_key))
        return ""
