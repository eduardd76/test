"""IM channel model."""
from __future__ import annotations
from sqlalchemy import Column, String, BigInteger, Boolean, Text, JSON, ForeignKey
from app.models.base import db, TimestampMixin

class IMChannel(TimestampMixin, db.Model):
    __tablename__ = "im_channels"
    id = Column(String(36), primary_key=True)
    tenant_id = Column(BigInteger, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    platform = Column(String(30), nullable=False)  # feishu | dingtalk | wechat | wecom | slack | telegram | mattermost | qqbot | yunzhijia
    name = Column(String(255), nullable=False)
    agent_id = Column(String(36), nullable=True)
    encrypted_credentials = Column(Text, default="")
    config = Column(JSON, default=dict)
    status = Column(String(20), default="active")
