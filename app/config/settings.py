"""
Central settings for the WeKnora Python backend.

Mirrors every section of the original Go config (config.yaml + .env).
Values are loaded once at startup via pydantic-settings and cached.
"""
from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class ServerSettings(BaseSettings):
    host: str = "0.0.0.0"
    port: int = 8080
    shutdown_timeout: int = 30
    gin_mode: str = Field("debug", alias="GIN_MODE")


class DatabaseSettings(BaseSettings):
    """Postgres (primary store) and SQLite (lite mode) DSN."""
    model_config = SettingsConfigDict(env_prefix="DB_")

    driver: str = "postgres"
    host: str = "localhost"
    port: int = 5432
    user: str = "weknora"
    password: str = ""
    name: str = "weknora"
    ssl_mode: str = "disable"
    max_open_conns: int = 50
    max_idle_conns: int = 10
    sqlite_path: str = ""

    @property
    def sqlalchemy_uri(self) -> str:
        if self.driver == "sqlite":
            return f"sqlite:///{self.sqlite_path or ':memory:'}"
        return (
            f"postgresql+psycopg2://{self.user}:{self.password}"
            f"@{self.host}:{self.port}/{self.name}"
            f"?sslmode={self.ssl_mode}"
        )


class RedisSettings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="REDIS_")

    host: str = "localhost"
    port: int = 6379
    password: str = ""
    db: int = 0

    @property
    def url(self) -> str:
        auth = f":{self.password}@" if self.password else ""
        return f"redis://{auth}{self.host}:{self.port}/{self.db}"


class VectorStoreSettings(BaseSettings):
    """Which vector store backend to use and its connection details."""
    model_config = SettingsConfigDict(env_prefix="VECTOR_STORE_")

    type: str = "pgvector"  # pgvector | milvus | qdrant | weaviate | elasticsearch | opensearch | tencent_vectordb | sqlite

    # pgvector (reuses main DB by default)
    pgvector_dsn: str = ""

    # Milvus
    milvus_address: str = "localhost:19530"
    milvus_token: str = ""
    milvus_db_name: str = "default"

    # Qdrant
    qdrant_host: str = "localhost"
    qdrant_port: int = 6334
    qdrant_api_key: str = ""
    qdrant_grpc: bool = True

    # Weaviate
    weaviate_host: str = "localhost"
    weaviate_port: int = 8080
    weaviate_grpc_port: int = 50051
    weaviate_api_key: str = ""

    # Elasticsearch
    es_addresses: str = "http://localhost:9200"
    es_username: str = ""
    es_password: str = ""
    es_version: int = 8  # 7 or 8

    # OpenSearch
    opensearch_addresses: str = "https://localhost:9200"
    opensearch_username: str = ""
    opensearch_password: str = ""

    # Tencent VectorDB
    tencent_vdb_url: str = ""
    tencent_vdb_api_key: str = ""

    # Neo4j (knowledge graph)
    neo4j_uri: str = "bolt://localhost:7687"
    neo4j_user: str = "neo4j"
    neo4j_password: str = ""


class StorageSettings(BaseSettings):
    """File / object storage backend."""
    model_config = SettingsConfigDict(env_prefix="STORAGE_")

    type: str = "local"  # local | minio | s3 | cos | tos | oss | ks3
    local_path: str = "./data/files"
    minio_endpoint: str = "localhost:9000"
    minio_access_key: str = ""
    minio_secret_key: str = ""
    minio_bucket: str = "weknora"
    minio_secure: bool = False
    s3_region: str = ""
    s3_bucket: str = ""
    s3_access_key: str = ""
    s3_secret_key: str = ""


class ConversationSettings(BaseSettings):
    """RAG pipeline defaults."""
    model_config = SettingsConfigDict(env_prefix="CONVERSATION_")

    max_rounds: int = 5
    keyword_threshold: float = 0.3
    embedding_top_k: int = 30
    vector_threshold: float = 0.2
    rerank_threshold: float = 0.3
    rerank_top_k: int = 30
    fallback_strategy: str = "model"
    fallback_response: str = "Sorry, I am unable to answer this question."
    enable_rewrite: bool = True
    enable_query_expansion: bool = True
    enable_rerank: bool = True
    summary_max_input_chars: int = 8192
    summary_temperature: float = 0.3
    summary_max_tokens: int = 1024


class AuthSettings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="AUTH_")

    jwt_secret: str = Field("change-me-in-production", alias="JWT_SECRET")
    jwt_expires_hours: int = 24
    system_aes_key: str = Field("", alias="SYSTEM_AES_KEY")
    enable_registration: bool = True
    enable_oidc: bool = False
    oidc_issuer: str = ""
    oidc_client_id: str = ""
    oidc_client_secret: str = ""


class AgentSettings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="AGENT_")

    timeout: int = 300
    max_iterations: int = 20
    sandbox_type: str = "none"  # none | docker | e2b | cube


class DocReaderSettings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="DOCREADER_")

    addr: str = "localhost:50051"
    transport: str = "grpc"  # grpc | http | https


class LangfuseSettings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="LANGFUSE_")

    enabled: bool = False
    public_key: str = ""
    secret_key: str = ""
    host: str = ""


class Settings(BaseSettings):
    """Root settings aggregating every sub-section."""
    model_config = SettingsConfigDict(
        env_file=os.getenv("ENV_FILE", ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    server: ServerSettings = ServerSettings()
    database: DatabaseSettings = DatabaseSettings()
    redis: RedisSettings = RedisSettings()
    vector_store: VectorStoreSettings = VectorStoreSettings()
    storage: StorageSettings = StorageSettings()
    conversation: ConversationSettings = ConversationSettings()
    auth: AuthSettings = AuthSettings()
    agent: AgentSettings = AgentSettings()
    docreader: DocReaderSettings = DocReaderSettings()
    langfuse: LangfuseSettings = LangfuseSettings()

    # Misc top-level
    auto_migrate: bool = Field(True, alias="AUTO_MIGRATE")
    tz: str = Field("UTC", alias="TZ")
    log_level: str = Field("debug", alias="LOG_LEVEL")
    app_external_url: str = Field("", alias="APP_EXTERNAL_URL")
    weknora_language: str = Field("en-US", alias="WEKNORA_LANGUAGE")
    weknora_trusted_proxies: str = Field("", alias="WEKNORA_TRUSTED_PROXIES")
    enable_rbac: bool = Field(False, alias="ENABLE_RBAC")


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
