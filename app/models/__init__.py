"""SQLAlchemy ORM models – mirrors internal/types in the Go backend."""

from app.models.base import db, TimestampMixin
from app.models.user import User
from app.models.tenant import Tenant, TenantMember, TenantAPIKey, TenantInvitation
from app.models.knowledge_base import KnowledgeBase, KnowledgeBaseConfig
from app.models.knowledge import Knowledge, KnowledgeSpan
from app.models.chunk import Chunk, ChunkRevision
from app.models.session import Session
from app.models.message import Message, MessageSuggestion
from app.models.model import ModelConfig, ModelCredential
from app.models.agent import CustomAgent, AgentPrompt, AgentGrant
from app.models.faq import FAQEntry
from app.models.tag import KnowledgeTag
from app.models.wiki import WikiPage, WikiFolder, WikiRevision, WikiIssue
from app.models.mcp import MCPService, MCPToolApproval, MCPOAuth, MCPEndpoint
from app.models.datasource import DataSource, DataSourceCredential
from app.models.memory import MemoryItem, MemoryTopic, MemoryDocument, MemorySettings
from app.models.automation import Automation, AutomationRun, Notification, AutomationGrant
from app.models.embed_channel import EmbedChannel
from app.models.im_channel import IMChannel
from app.models.evaluation import EvaluationDataset, EvaluationRun
from app.models.audit_log import AuditLog
from app.models.system_setting import SystemSetting
from app.models.organization import Organization
from app.models.sandbox import SandboxConfig, SandboxSkill, SkillCatalogEntry
from app.models.credential_vault import CredentialVaultEntry
from app.models.web_search import WebSearchProvider, WebSearchCredential
from app.models.storage_backend import StorageBackend
from app.models.graph import GraphSearchEvidence
from app.models.user_favorite import UserResourceFavorite

__all__ = [
    "db",
    "User", "Tenant", "TenantMember", "TenantAPIKey", "TenantInvitation",
    "KnowledgeBase", "KnowledgeBaseConfig", "Knowledge", "KnowledgeSpan",
    "Chunk", "ChunkRevision", "Session", "Message", "MessageSuggestion",
    "ModelConfig", "ModelCredential", "CustomAgent", "AgentPrompt", "AgentGrant",
    "FAQEntry", "KnowledgeTag",
    "WikiPage", "WikiFolder", "WikiRevision", "WikiIssue",
    "MCPService", "MCPToolApproval", "MCPOAuth", "MCPEndpoint",
    "DataSource", "DataSourceCredential",
    "MemoryItem", "MemoryTopic", "MemoryDocument", "MemorySettings",
    "Automation", "AutomationRun", "Notification", "AutomationGrant",
    "EmbedChannel", "IMChannel",
    "EvaluationDataset", "EvaluationRun",
    "AuditLog", "SystemSetting", "Organization",
    "SandboxConfig", "SandboxSkill", "SkillCatalogEntry",
    "CredentialVaultEntry",
    "WebSearchProvider", "WebSearchCredential", "StorageBackend",
    "GraphSearchEvidence", "UserResourceFavorite",
]
