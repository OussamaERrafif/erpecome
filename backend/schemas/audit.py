from datetime import datetime, date
from typing import Dict, List, Optional, Any
from uuid import UUID
from pydantic import BaseModel, Field

from .base import BaseModelWithUUID, TimestampMixin
from .enums import AuditAction, AuditResource

# 13. Audit Logging

class AuditLogBase(BaseModel):
    user_id: Optional[UUID] = None
    action: AuditAction
    resource: AuditResource
    resource_id: Optional[UUID] = None
    old_values: Optional[Dict[str, Any]] = None
    new_values: Optional[Dict[str, Any]] = None
    ip_address: Optional[str] = Field(None, max_length=45)
    user_agent: Optional[str] = None
    session_id: Optional[str] = Field(None, max_length=255)
    timestamp: datetime
    metadata: Optional[Dict[str, Any]] = None

class AuditLogCreate(AuditLogBase):
    pass

class AuditLog(AuditLogBase, BaseModelWithUUID):
    class Config:
        from_attributes = True

class AuditLogSummaryBase(BaseModel):
    date: date
    total_actions: int = Field(default=0, ge=0)
    actions_by_type: Dict[str, int] = Field(default_factory=dict)
    actions_by_resource: Dict[str, int] = Field(default_factory=dict)
    unique_users: int = Field(default=0, ge=0)

class AuditLogSummaryCreate(AuditLogSummaryBase):
    pass

class AuditLogSummary(AuditLogSummaryBase, BaseModelWithUUID):
    class Config:
        from_attributes = True

class SecurityEventBase(BaseModel):
    user_id: Optional[UUID] = None
    event_type: str = Field(..., max_length=100)
    severity: str = Field(..., max_length=20)
    description: str
    ip_address: Optional[str] = Field(None, max_length=45)
    user_agent: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    resolved_at: Optional[datetime] = None
    resolved_by: Optional[UUID] = None

class SecurityEventCreate(SecurityEventBase):
    pass

class SecurityEventUpdate(BaseModel):
    resolved_at: Optional[datetime] = None
    resolved_by: Optional[UUID] = None

class SecurityEvent(SecurityEventBase, BaseModelWithUUID, TimestampMixin):
    class Config:
        from_attributes = True