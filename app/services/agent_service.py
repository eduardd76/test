"""Agent service stub."""
from __future__ import annotations
import uuid
from typing import Optional
from app.models.base import db
from app.models.agent import CustomAgent

class AgentService:
    @staticmethod
    def create(tenant_id: int, creator_id: str, **kwargs) -> CustomAgent:
        agent = CustomAgent(id=str(uuid.uuid4()), tenant_id=tenant_id, creator_id=creator_id, **kwargs)
        db.session.add(agent)
        db.session.commit()
        return agent

    @staticmethod
    def get(agent_id: str) -> Optional[CustomAgent]:
        return db.session.query(CustomAgent).get(agent_id)

    @staticmethod
    def list_for_tenant(tenant_id: int) -> list[CustomAgent]:
        return db.session.query(CustomAgent).filter_by(tenant_id=tenant_id, status="active").all()
