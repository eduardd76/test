# WeKnora Python Backend

A Python/Flask reimplementation of the [WeKnora](https://github.com/Tencent/WeKnora) Go backend.

> **Based on** Tencent WeKnora v0.9.1 (MIT License). This is a clean-room Python
> reimplementation of the backend API and services. The original frontend, Docker
> infrastructure, and documentation remain compatible.

## Architecture

```
app/
├── api/v1/           # Flask blueprints (routes) – mirrors internal/router
├── config/           # Settings & prompt templates – mirrors internal/config
├── middleware/        # Auth, RBAC, request tracking – mirrors internal/middleware
├── models/           # SQLAlchemy ORM models – mirrors internal/types
├── repositories/     # Data access layer
│   └── retriever/    # Vector store backends (pgvector, Milvus, Qdrant, Weaviate,
│                     #   Elasticsearch, OpenSearch, TencentVDB, SQLite)
├── services/         # Business logic – mirrors internal/application/service
│   ├── chat_service  # RAG pipeline (rewrite → embed → retrieve → rerank → LLM)
│   ├── model_service # OpenAI-compatible LLM proxy
│   └── ...
├── infrastructure/   # Doc parsing, web search, chunker
├── utils/            # Logging, crypto, context helpers
└── factory.py        # Flask app factory (DI wiring – mirrors container.go)
```

## Supported Vector Stores

| Backend | Status |
|---------|--------|
| **pgvector** (PostgreSQL) | ✅ Full |
| **Milvus** | ✅ Full |
| **Qdrant** | ✅ Full |
| **Weaviate** | ✅ Full |
| **Elasticsearch** (v7/v8) | ✅ Full |
| **OpenSearch** | ✅ Full |
| **Tencent VectorDB** | 🔧 Stub |
| **SQLite-vec** (lite mode) | 🔧 Stub |

## Quick Start

```bash
# 1. Clone and install
git clone <this-repo>
cd weknora-python
pip install -e ".[dev]"

# 2. Configure
cp .env.example .env
# Edit .env with your database, Redis, and model credentials

# 3. Run
python run.py

# Or with Docker Compose
docker compose up -d
```

## API Endpoints

All endpoints live under `/api/v1` and match the original WeKnora API contract:

- **Auth**: `POST /auth/register`, `POST /auth/login`, `GET /auth/me`
- **Tenants**: CRUD + API keys + members
- **Knowledge Bases**: CRUD + hybrid search + copy/duplicate
- **Knowledge**: File upload, URL, manual + parsing pipeline
- **Chunks**: List, update (with revision history), delete
- **Sessions**: CRUD + pin
- **Messages**: Load, delete, search
- **Chat**: `POST /chat/:session_id` (SSE streaming + sync)
- **Models**: CRUD for LLM/embedding/rerank providers
- **Agents**: Custom agent CRUD + tools + MCP bindings
- **FAQ**: CRUD + import/export + search
- **Wiki**: Pages, folders, revisions, graph, issues
- **Memory**: Long-term user memory (items, topics, documents)
- **MCP**: Service registration, tool approval, OAuth, endpoints
- **Data Sources**: Auto-sync connectors (Feishu, Confluence, GitLab, etc.)
- **Automations**: Trigger-based agent runs + notifications
- **Evaluation**: Dataset + run management
- **System**: Settings, admin, deployment capabilities
- **Embed**: Web widget channels
- **IM**: Multi-platform bot channels
- **Graph**: Knowledge graph search

## License

This project is a derivative of [Tencent/WeKnora](https://github.com/Tencent/WeKnora),
licensed under the **MIT License**. See [LICENSE](LICENSE) for details.
