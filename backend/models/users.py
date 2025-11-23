from sqlalchemy import Column, String, Boolean, DateTime, Integer, Text, ForeignKey, DECIMAL, JSON, Date
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from .base import Base, BaseModelWithUUID, TimestampMixin, SoftDeleteMixin
from typing import Optional

# 1. Users & Authentication

class User(Base, BaseModelWithUUID, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "users"

    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    phone = Column(String(30))
    is_active = Column(Boolean, default=True, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)
    email_verified_at = Column(DateTime(timezone=True))
    last_login_at = Column(DateTime(timezone=True))
    profile_image_url = Column(String(500))

    # Relationships
    roles = relationship(
        "Role",
        secondary="user_roles",
        back_populates="users",
        lazy="selectin"
    )
    payment_methods = relationship("PaymentMethod", back_populates="user", foreign_keys="PaymentMethod.user_id")

    def has_permission(self, resource: str, action: str) -> bool:
        """
        Check if the user has a specific permission.
        
        Args:
            resource: The resource to check permission for (e.g., 'products', 'orders', 'users')
            action: The action to check permission for (e.g., 'create', 'read', 'update', 'delete')
            
        Returns:
            bool: True if user has the permission, False otherwise
        """
        # Superadmin has all permissions
        if self.has_role("superadmin"):
            return True
        
        # Check if user has the specific permission through their roles
        for role in self.roles:
            if not role.is_active:
                continue
            for permission in role.permissions:
                if not permission.is_active:
                    continue
                if permission.resource == resource and permission.action == action:
                    return True
        
        return False
    
    def has_role(self, role_name: str) -> bool:
        """
        Check if the user has a specific role.
        
        Args:
            role_name: The name of the role to check
            
        Returns:
            bool: True if user has the role, False otherwise
        """
        return any(role.name == role_name and role.is_active for role in self.roles)
    
    def get_permissions(self) -> list[dict]:
        """
        Get all permissions for the user across all their active roles.
        
        Returns:
            list: List of permission dictionaries with resource and action
        """
        permissions = []
        seen = set()
        
        for role in self.roles:
            if not role.is_active:
                continue
            for permission in role.permissions:
                if not permission.is_active:
                    continue
                key = (permission.resource, permission.action)
                if key not in seen:
                    seen.add(key)
                    permissions.append({
                        "resource": permission.resource,
                        "action": permission.action,
                        "name": permission.name,
                        "display_name": permission.display_name
                    })
        
        return permissions

class UserVerification(Base, BaseModelWithUUID, TimestampMixin):
    __tablename__ = "user_verifications"

    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    verification_type = Column(String(50), nullable=False)  # email, phone, etc.
    verification_code = Column(String(10), nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    is_used = Column(Boolean, default=False, nullable=False)

class UserSession(Base, BaseModelWithUUID, TimestampMixin):
    __tablename__ = "user_sessions"

    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    session_token = Column(String(255), unique=True, nullable=False)
    ip_address = Column(String(45))
    user_agent = Column(Text)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)