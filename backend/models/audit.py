from sqlalchemy import Column, String, Integer, ForeignKey, DECIMAL, DateTime, Date, JSON, Text, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from .base import Base, BaseModelWithUUID, TimestampMixin

# 13. Audit Logging

class AuditLog(Base, BaseModelWithUUID):
    __tablename__ = "audit_logs"

    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    action = Column(String(50), nullable=False)
    resource = Column(String(50), nullable=False)
    resource_id = Column(UUID(as_uuid=True))
    old_values = Column(JSON)
    new_values = Column(JSON)
    ip_address = Column(String(45))
    user_agent = Column(Text)
    session_id = Column(String(255))
    timestamp = Column(DateTime(timezone=True), nullable=False)
    audit_metadata = Column(JSON)

class AuditLogSummary(Base, BaseModelWithUUID):
    __tablename__ = "audit_log_summaries"

    date = Column(Date, nullable=False)
    total_actions = Column(Integer, default=0)
    actions_by_type = Column(JSON, default=dict)
    actions_by_resource = Column(JSON, default=dict)
    unique_users = Column(Integer, default=0)

class SecurityEvent(Base, BaseModelWithUUID, TimestampMixin):
    __tablename__ = "security_events"

    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    event_type = Column(String(100), nullable=False)
    severity = Column(String(20), nullable=False)
    description = Column(Text, nullable=False)
    ip_address = Column(String(45))
    user_agent = Column(Text)
    event_metadata = Column(JSON)
    resolved_at = Column(DateTime(timezone=True))
    resolved_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))