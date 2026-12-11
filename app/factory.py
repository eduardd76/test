"""Flask application factory – mirrors container.go DI wiring."""
from __future__ import annotations

from flask import Flask
from flask_cors import CORS

from app.config.settings import get_settings
from app.models.base import db
from app.middleware.request_id import request_id_middleware
from app.middleware.error_handler import register_error_handlers
from app.api.v1 import register_api_v1
from app.utils.logger import configure_logging, get_logger


log = get_logger("factory")

# Module-level singletons (populated on first create_app)
_chat_service = None


def create_app(config_override: dict | None = None) -> Flask:
    """Create and configure the Flask application."""
    settings = get_settings()
    configure_logging(settings.log_level)

    app = Flask(__name__)

    # Core Flask config
    app.config["SQLALCHEMY_DATABASE_URI"] = settings.database.sqlalchemy_uri
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
        "pool_size": settings.database.max_open_conns,
        "max_overflow": settings.database.max_idle_conns,
    }
    app.config["SECRET_KEY"] = settings.auth.jwt_secret
    if config_override:
        app.config.update(config_override)

    # Extensions
    db.init_app(app)
    CORS(app, resources={r"/*": {
        "origins": "*",
        "allow_headers": [
            "Origin", "Content-Type", "Accept", "Authorization",
            "X-API-Key", "X-Request-ID", "X-Tenant-ID",
            "X-Embed-Session", "X-External-User-ID",
            "MCP-Protocol-Version", "Mcp-Session-Id",
        ],
        "expose_headers": ["Content-Length", "Access-Control-Allow-Origin", "Mcp-Session-Id"],
        "supports_credentials": True,
        "max_age": 43200,
    }})

    # Middleware
    request_id_middleware(app)
    register_error_handlers(app)

    # Health check
    @app.route("/health")
    def health():
        return {"status": "ok"}

    # API routes
    register_api_v1(app)

    # Create tables if auto-migrate
    if settings.auto_migrate:
        with app.app_context():
            db.create_all()
            log.info("Database tables created/verified")

    # Wire up services (DI equivalent of container.go)
    _wire_services(app)

    log.info(f"WeKnora Python backend ready on {settings.server.host}:{settings.server.port}")
    return app


def _wire_services(app: Flask) -> None:
    """Initialize service singletons (mirrors BuildContainer in Go)."""
    global _chat_service

    from app.services.embedding_service import EmbeddingService
    from app.services.retrieval_service import RetrievalService
    from app.services.rerank_service import RerankService
    from app.services.model_service import ModelService
    from app.services.memory_service import MemoryService
    from app.services.chat_service import ChatService

    embedding_svc = EmbeddingService()
    model_svc = ModelService()
    retrieval_svc = RetrievalService()
    rerank_svc = RerankService()
    memory_svc = MemoryService()

    _chat_service = ChatService(
        retrieval_service=retrieval_svc,
        rerank_service=rerank_svc,
        embedding_service=embedding_svc,
        model_service=model_svc,
        memory_service=memory_svc,
    )


def get_chat_service():
    return _chat_service
