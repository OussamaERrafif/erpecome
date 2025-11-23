from sqlalchemy import Column, String, Boolean, Text, ForeignKey, Table
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from config import settings
from .base import Base, BaseModelWithUUID, TimestampMixin, SoftDeleteMixin

# Determine UUID column type based on database
if settings.DATABASE_TYPE.lower() == "postgresql":
    uuid_column = UUID(as_uuid=True)
else:  # sqlite
    uuid_column = String(36)

# Association table for Role-Permission many-to-many relationship
role_permissions = Table(
    'role_permissions',
    Base.metadata,
    Column('role_id', uuid_column, ForeignKey('roles.id', ondelete='CASCADE'), primary_key=True),
    Column('permission_id', uuid_column, ForeignKey('permissions.id', ondelete='CASCADE'), primary_key=True),
    Column('created_at', TimestampMixin.created_at.type, default=TimestampMixin.created_at.default)
)

# Association table for User-Role many-to-many relationship
user_roles = Table(
    'user_roles',
    Base.metadata,
    Column('user_id', uuid_column, ForeignKey('users.id', ondelete='CASCADE'), primary_key=True),
    Column('role_id', uuid_column, ForeignKey('roles.id', ondelete='CASCADE'), primary_key=True),
    Column('created_at', TimestampMixin.created_at.type, default=TimestampMixin.created_at.default)
)


class Role(Base, BaseModelWithUUID, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "roles"

    name = Column(String(100), unique=True, nullable=False, index=True)
    display_name = Column(String(255), nullable=False)
    description = Column(Text)
    is_system = Column(Boolean, default=False, nullable=False)  # System roles cannot be deleted
    is_active = Column(Boolean, default=True, nullable=False)

    # Relationships
    permissions = relationship(
        "Permission",
        secondary=role_permissions,
        back_populates="roles",
        lazy="selectin"
    )
    users = relationship(
        "User",
        secondary=user_roles,
        back_populates="roles"
    )


class Permission(Base, BaseModelWithUUID, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "permissions"

    name = Column(String(100), unique=True, nullable=False, index=True)
    display_name = Column(String(255), nullable=False)
    description = Column(Text)
    resource = Column(String(100), nullable=False)  # e.g., 'products', 'orders', 'users'
    action = Column(String(50), nullable=False)  # e.g., 'create', 'read', 'update', 'delete'
    is_system = Column(Boolean, default=False, nullable=False)  # System permissions cannot be deleted
    is_active = Column(Boolean, default=True, nullable=False)

    # Relationships
    roles = relationship(
        "Role",
        secondary=role_permissions,
        back_populates="permissions"
    )
