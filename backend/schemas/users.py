from datetime import datetime, date
from typing import Dict, List, Optional, Any
from uuid import UUID
from pydantic import BaseModel, Field, EmailStr

from .base import BaseModelWithUUID, TimestampMixin, SoftDeleteMixin
from .enums import UserStatus, VerificationType

# Import TYPE_CHECKING to avoid circular imports
from typing import TYPE_CHECKING, ForwardRef
if TYPE_CHECKING:
    from .roles import Role as RoleSchema

# Forward reference for Role
RoleRef = ForwardRef('Role')

# 1. Core Users & Authentication

class UserBase(BaseModel):
    email: EmailStr
    first_name: Optional[str] = Field(None, max_length=100)
    last_name: Optional[str] = Field(None, max_length=100)
    phone: Optional[str] = Field(None, max_length=30)

class UserCreate(UserBase):
    password: str = Field(..., min_length=8)
    role_ids: List[UUID] = Field(default_factory=list, description="List of role IDs to assign to user")

class UserUpdate(BaseModel):
    first_name: Optional[str] = Field(None, max_length=100)
    last_name: Optional[str] = Field(None, max_length=100)
    phone: Optional[str] = Field(None, max_length=30)
    profile_image_url: Optional[str] = Field(None, max_length=500)
    role_ids: Optional[List[UUID]] = Field(None, description="List of role IDs to assign to user")

class User(UserBase, BaseModelWithUUID, TimestampMixin, SoftDeleteMixin):
    is_active: bool = True
    is_verified: bool = False
    email_verified_at: Optional[datetime] = None
    last_login_at: Optional[datetime] = None
    profile_image_url: Optional[str] = None
    roles: List['Role'] = Field(default_factory=list, description="User roles")
    
    class Config:
        from_attributes = True

class UserVerificationBase(BaseModel):
    user_id: UUID
    verification_type: VerificationType
    verification_code: str = Field(..., max_length=10)
    expires_at: datetime

class UserVerificationCreate(UserVerificationBase):
    pass

class UserVerification(UserVerificationBase, BaseModelWithUUID):
    is_used: bool = False
    created_at: datetime
    
    class Config:
        from_attributes = True

class UserSessionBase(BaseModel):
    user_id: UUID
    session_token: str = Field(..., max_length=255)
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    expires_at: datetime

class UserSessionCreate(UserSessionBase):
    pass

class UserSessionUpdate(BaseModel):
    is_active: Optional[bool] = None

class UserSession(UserSessionBase, BaseModelWithUUID):
    is_active: bool = True
    created_at: datetime
    
    class Config:
        from_attributes = True

# Import Role after User is defined to avoid circular import issues
from .roles import Role
# Update forward references
User.model_rebuild()