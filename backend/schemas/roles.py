from datetime import datetime
from typing import List, Optional
from uuid import UUID
from pydantic import BaseModel, Field

from .base import BaseModelWithUUID, TimestampMixin, SoftDeleteMixin

# Permission Schemas

class PermissionBase(BaseModel):
    name: str = Field(..., max_length=100, description="Unique permission name (e.g., 'products.create')")
    display_name: str = Field(..., max_length=255, description="Human-readable permission name")
    description: Optional[str] = Field(None, description="Description of what this permission allows")
    resource: str = Field(..., max_length=100, description="Resource type (e.g., 'products', 'orders')")
    action: str = Field(..., max_length=50, description="Action type (e.g., 'create', 'read', 'update', 'delete')")
    is_system: bool = Field(default=False, description="System permissions cannot be deleted")
    is_active: bool = Field(default=True, description="Whether this permission is active")


class PermissionCreate(PermissionBase):
    pass


class PermissionUpdate(BaseModel):
    display_name: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = None
    is_active: Optional[bool] = None


class Permission(PermissionBase, BaseModelWithUUID, TimestampMixin, SoftDeleteMixin):
    class Config:
        from_attributes = True


# Role Schemas

class RoleBase(BaseModel):
    name: str = Field(..., max_length=100, description="Unique role name (e.g., 'admin', 'manager')")
    display_name: str = Field(..., max_length=255, description="Human-readable role name")
    description: Optional[str] = Field(None, description="Description of this role")
    is_system: bool = Field(default=False, description="System roles cannot be deleted")
    is_active: bool = Field(default=True, description="Whether this role is active")


class RoleCreate(RoleBase):
    permission_ids: List[UUID] = Field(default_factory=list, description="List of permission IDs to assign to this role")


class RoleUpdate(BaseModel):
    display_name: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = None
    is_active: Optional[bool] = None
    permission_ids: Optional[List[UUID]] = Field(None, description="List of permission IDs to assign to this role")


class Role(RoleBase, BaseModelWithUUID, TimestampMixin, SoftDeleteMixin):
    permissions: List[Permission] = Field(default_factory=list)
    
    class Config:
        from_attributes = True


class RoleWithPermissions(Role):
    """Role with full permission details"""
    pass


# Response schemas for assignments

class RoleAssignment(BaseModel):
    user_id: UUID
    role_id: UUID
    assigned_at: datetime


class PermissionAssignment(BaseModel):
    role_id: UUID
    permission_id: UUID
    assigned_at: datetime
