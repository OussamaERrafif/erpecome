from datetime import datetime, date
from typing import Dict, List, Optional, Any
from uuid import UUID
from pydantic import BaseModel, Field, EmailStr

from .base import BaseModelWithUUID, TimestampMixin, SoftDeleteMixin

# Client Schemas

class ClientBase(BaseModel):
    email: EmailStr
    first_name: str = Field(..., max_length=100)
    last_name: str = Field(..., max_length=100)
    phone: Optional[str] = Field(None, max_length=30)
    date_of_birth: Optional[date] = None
    gender: Optional[str] = Field(None, max_length=20)


class ClientCreate(ClientBase):
    password: str = Field(..., min_length=8, description="Client password (min 8 characters)")
    newsletter_subscribed: bool = Field(default=False)
    marketing_consent: bool = Field(default=False)


class ClientUpdate(BaseModel):
    first_name: Optional[str] = Field(None, max_length=100)
    last_name: Optional[str] = Field(None, max_length=100)
    phone: Optional[str] = Field(None, max_length=30)
    date_of_birth: Optional[date] = None
    gender: Optional[str] = Field(None, max_length=20)
    profile_image_url: Optional[str] = Field(None, max_length=500)
    avatar_url: Optional[str] = Field(None, max_length=500)
    timezone: Optional[str] = Field(None, max_length=50)
    locale: Optional[str] = Field(None, max_length=10)
    preferences: Optional[Dict[str, Any]] = None
    communication_preferences: Optional[Dict[str, Any]] = None
    newsletter_subscribed: Optional[bool] = None
    marketing_consent: Optional[bool] = None


class Client(ClientBase, BaseModelWithUUID, TimestampMixin, SoftDeleteMixin):
    is_active: bool = True
    is_verified: bool = False
    email_verified_at: Optional[datetime] = None
    phone_verified: bool = False
    phone_verified_at: Optional[datetime] = None
    profile_image_url: Optional[str] = None
    avatar_url: Optional[str] = None
    timezone: str = "UTC"
    locale: str = "en-US"
    last_login_at: Optional[datetime] = None
    last_login_ip: Optional[str] = None
    login_attempts: int = 0
    account_locked_until: Optional[datetime] = None
    preferences: Optional[Dict[str, Any]] = None
    communication_preferences: Optional[Dict[str, Any]] = None
    newsletter_subscribed: bool = False
    marketing_consent: bool = False
    
    class Config:
        from_attributes = True


class ClientLogin(BaseModel):
    email: EmailStr
    password: str


class ClientPasswordChange(BaseModel):
    old_password: str
    new_password: str = Field(..., min_length=8)


class ClientPasswordReset(BaseModel):
    email: EmailStr


class ClientPasswordResetConfirm(BaseModel):
    token: str
    new_password: str = Field(..., min_length=8)


# Client Verification Schemas

class ClientVerificationBase(BaseModel):
    client_id: UUID
    verification_type: str = Field(..., max_length=50)


class ClientVerificationCreate(ClientVerificationBase):
    verification_code: str = Field(..., max_length=10)
    expires_at: datetime


class ClientVerification(ClientVerificationBase, BaseModelWithUUID, TimestampMixin):
    token_hash: Optional[str] = None
    expires_at: datetime
    is_used: bool = False
    
    class Config:
        from_attributes = True


class ClientVerifyEmail(BaseModel):
    token: str
    code: str


class ClientVerifyPhone(BaseModel):
    phone: str
    code: str


# Client Session Schemas

class ClientSessionBase(BaseModel):
    client_id: UUID


class ClientSessionCreate(ClientSessionBase):
    session_token: str
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    expires_at: datetime


class ClientSession(ClientSessionBase, BaseModelWithUUID, TimestampMixin):
    session_token: str
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    expires_at: datetime
    is_active: bool = True
    
    class Config:
        from_attributes = True
