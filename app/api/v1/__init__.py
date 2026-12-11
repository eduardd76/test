"""API v1 blueprint registration – mirrors internal/router in Go."""
from flask import Blueprint

from app.api.v1.auth import auth_bp
from app.api.v1.tenants import tenants_bp
from app.api.v1.knowledge_bases import kb_bp
from app.api.v1.knowledge import knowledge_bp
from app.api.v1.chunks import chunks_bp
from app.api.v1.sessions import sessions_bp
from app.api.v1.messages import messages_bp
from app.api.v1.chat import chat_bp
from app.api.v1.models import models_bp
from app.api.v1.agents import agents_bp
from app.api.v1.faq import faq_bp
from app.api.v1.wiki import wiki_bp
from app.api.v1.memory import memory_bp
from app.api.v1.mcp import mcp_bp
from app.api.v1.datasources import datasources_bp
from app.api.v1.automations import automations_bp
from app.api.v1.evaluation import evaluation_bp
from app.api.v1.system import system_bp
from app.api.v1.embed import embed_bp
from app.api.v1.im import im_bp
from app.api.v1.graph import graph_bp
from app.api.v1.skills import skills_bp
from app.api.v1.organizations import organizations_bp
from app.api.v1.files import files_bp


def register_api_v1(app):
    """Register all /api/v1 blueprints."""
    v1 = Blueprint("v1", __name__, url_prefix="/api/v1")
    for bp in [
        auth_bp, tenants_bp, kb_bp, knowledge_bp, chunks_bp,
        sessions_bp, messages_bp, chat_bp, models_bp, agents_bp,
        faq_bp, wiki_bp, memory_bp, mcp_bp, datasources_bp,
        automations_bp, evaluation_bp, system_bp, embed_bp, im_bp,
        graph_bp, skills_bp, organizations_bp, files_bp,
    ]:
        v1.register_blueprint(bp)
    app.register_blueprint(v1)
