from typing import List, Optional
from uuid import UUID
from sqlalchemy.orm import Session
from sqlalchemy import and_

from models.roles import Role, Permission, role_permissions
from schemas.roles import RoleCreate, RoleUpdate, PermissionCreate, PermissionUpdate


# Permission CRUD operations

def get_permission(db: Session, permission_id: UUID) -> Optional[Permission]:
    """Get a permission by ID"""
    return db.query(Permission).filter(
        and_(Permission.id == permission_id, Permission.deleted_at.is_(None))
    ).first()


def get_permission_by_name(db: Session, name: str) -> Optional[Permission]:
    """Get a permission by name"""
    return db.query(Permission).filter(
        and_(Permission.name == name, Permission.deleted_at.is_(None))
    ).first()


def get_permissions(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    resource: Optional[str] = None,
    action: Optional[str] = None,
    is_active: Optional[bool] = None
) -> List[Permission]:
    """Get all permissions with optional filters"""
    query = db.query(Permission).filter(Permission.deleted_at.is_(None))
    
    if resource:
        query = query.filter(Permission.resource == resource)
    if action:
        query = query.filter(Permission.action == action)
    if is_active is not None:
        query = query.filter(Permission.is_active == is_active)
    
    return query.offset(skip).limit(limit).all()


def create_permission(db: Session, permission: PermissionCreate) -> Permission:
    """Create a new permission"""
    db_permission = Permission(**permission.model_dump())
    db.add(db_permission)
    db.commit()
    db.refresh(db_permission)
    return db_permission


def update_permission(
    db: Session,
    permission_id: UUID,
    permission_update: PermissionUpdate
) -> Optional[Permission]:
    """Update a permission"""
    db_permission = get_permission(db, permission_id)
    if not db_permission:
        return None
    
    update_data = permission_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_permission, field, value)
    
    db.commit()
    db.refresh(db_permission)
    return db_permission


def delete_permission(db: Session, permission_id: UUID) -> bool:
    """Soft delete a permission (only if not system permission)"""
    db_permission = get_permission(db, permission_id)
    if not db_permission or db_permission.is_system:
        return False
    
    from datetime import datetime
    db_permission.deleted_at = datetime.utcnow()
    db.commit()
    return True


# Role CRUD operations

def get_role(db: Session, role_id: UUID) -> Optional[Role]:
    """Get a role by ID with permissions"""
    return db.query(Role).filter(
        and_(Role.id == role_id, Role.deleted_at.is_(None))
    ).first()


def get_role_by_name(db: Session, name: str) -> Optional[Role]:
    """Get a role by name"""
    return db.query(Role).filter(
        and_(Role.name == name, Role.deleted_at.is_(None))
    ).first()


def get_roles(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    is_active: Optional[bool] = None
) -> List[Role]:
    """Get all roles with optional filters"""
    query = db.query(Role).filter(Role.deleted_at.is_(None))
    
    if is_active is not None:
        query = query.filter(Role.is_active == is_active)
    
    return query.offset(skip).limit(limit).all()


def create_role(db: Session, role: RoleCreate) -> Role:
    """Create a new role with permissions"""
    role_data = role.model_dump(exclude={'permission_ids'})
    db_role = Role(**role_data)
    
    # Add permissions if provided
    if role.permission_ids:
        permissions = db.query(Permission).filter(
            Permission.id.in_(role.permission_ids)
        ).all()
        db_role.permissions = permissions
    
    db.add(db_role)
    db.commit()
    db.refresh(db_role)
    return db_role


def update_role(
    db: Session,
    role_id: UUID,
    role_update: RoleUpdate
) -> Optional[Role]:
    """Update a role"""
    db_role = get_role(db, role_id)
    if not db_role:
        return None
    
    update_data = role_update.model_dump(exclude_unset=True, exclude={'permission_ids'})
    for field, value in update_data.items():
        setattr(db_role, field, value)
    
    # Update permissions if provided
    if role_update.permission_ids is not None:
        permissions = db.query(Permission).filter(
            Permission.id.in_(role_update.permission_ids)
        ).all()
        db_role.permissions = permissions
    
    db.commit()
    db.refresh(db_role)
    return db_role


def delete_role(db: Session, role_id: UUID) -> bool:
    """Soft delete a role (only if not system role)"""
    db_role = get_role(db, role_id)
    if not db_role or db_role.is_system:
        return False
    
    from datetime import datetime
    db_role.deleted_at = datetime.utcnow()
    db.commit()
    return True


def assign_permissions_to_role(
    db: Session,
    role_id: UUID,
    permission_ids: List[UUID]
) -> Optional[Role]:
    """Assign permissions to a role"""
    db_role = get_role(db, role_id)
    if not db_role:
        return None
    
    permissions = db.query(Permission).filter(
        Permission.id.in_(permission_ids)
    ).all()
    db_role.permissions = permissions
    
    db.commit()
    db.refresh(db_role)
    return db_role


def remove_permissions_from_role(
    db: Session,
    role_id: UUID,
    permission_ids: List[UUID]
) -> Optional[Role]:
    """Remove permissions from a role"""
    db_role = get_role(db, role_id)
    if not db_role:
        return None
    
    db_role.permissions = [
        p for p in db_role.permissions if p.id not in permission_ids
    ]
    
    db.commit()
    db.refresh(db_role)
    return db_role
