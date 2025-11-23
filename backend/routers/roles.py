from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from database import get_db
from schemas.roles import (
    Role, RoleCreate, RoleUpdate,
    Permission, PermissionCreate, PermissionUpdate
)
from crud import roles as crud_roles

router = APIRouter()


# Permission endpoints

@router.post("/permissions", response_model=Permission, status_code=status.HTTP_201_CREATED)
def create_permission(
    permission: PermissionCreate,
    db: Session = Depends(get_db)
):
    """Create a new permission"""
    # Check if permission already exists
    existing = crud_roles.get_permission_by_name(db, name=permission.name)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Permission with name '{permission.name}' already exists"
        )
    
    return crud_roles.create_permission(db, permission=permission)


@router.get("/permissions", response_model=List[Permission])
def list_permissions(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    resource: Optional[str] = None,
    action: Optional[str] = None,
    is_active: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    """List all permissions with optional filters"""
    return crud_roles.get_permissions(
        db,
        skip=skip,
        limit=limit,
        resource=resource,
        action=action,
        is_active=is_active
    )


@router.get("/permissions/{permission_id}", response_model=Permission)
def get_permission(
    permission_id: UUID,
    db: Session = Depends(get_db)
):
    """Get a specific permission by ID"""
    permission = crud_roles.get_permission(db, permission_id=permission_id)
    if not permission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Permission not found"
        )
    return permission


@router.put("/permissions/{permission_id}", response_model=Permission)
def update_permission(
    permission_id: UUID,
    permission_update: PermissionUpdate,
    db: Session = Depends(get_db)
):
    """Update a permission"""
    permission = crud_roles.update_permission(
        db,
        permission_id=permission_id,
        permission_update=permission_update
    )
    if not permission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Permission not found"
        )
    return permission


@router.delete("/permissions/{permission_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_permission(
    permission_id: UUID,
    db: Session = Depends(get_db)
):
    """Delete a permission (soft delete)"""
    permission = crud_roles.get_permission(db, permission_id=permission_id)
    if not permission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Permission not found"
        )
    
    if permission.is_system:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="System permissions cannot be deleted"
        )
    
    success = crud_roles.delete_permission(db, permission_id=permission_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to delete permission"
        )


# Role endpoints

@router.post("/roles", response_model=Role, status_code=status.HTTP_201_CREATED)
def create_role(
    role: RoleCreate,
    db: Session = Depends(get_db)
):
    """Create a new role with permissions"""
    # Check if role already exists
    existing = crud_roles.get_role_by_name(db, name=role.name)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Role with name '{role.name}' already exists"
        )
    
    return crud_roles.create_role(db, role=role)


@router.get("/roles", response_model=List[Role])
def list_roles(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    is_active: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    """List all roles with their permissions"""
    return crud_roles.get_roles(db, skip=skip, limit=limit, is_active=is_active)


@router.get("/roles/{role_id}", response_model=Role)
def get_role(
    role_id: UUID,
    db: Session = Depends(get_db)
):
    """Get a specific role by ID with permissions"""
    role = crud_roles.get_role(db, role_id=role_id)
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Role not found"
        )
    return role


@router.put("/roles/{role_id}", response_model=Role)
def update_role(
    role_id: UUID,
    role_update: RoleUpdate,
    db: Session = Depends(get_db)
):
    """Update a role"""
    role = crud_roles.update_role(db, role_id=role_id, role_update=role_update)
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Role not found"
        )
    return role


@router.delete("/roles/{role_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_role(
    role_id: UUID,
    db: Session = Depends(get_db)
):
    """Delete a role (soft delete)"""
    role = crud_roles.get_role(db, role_id=role_id)
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Role not found"
        )
    
    if role.is_system:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="System roles cannot be deleted"
        )
    
    success = crud_roles.delete_role(db, role_id=role_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to delete role"
        )


@router.post("/roles/{role_id}/permissions", response_model=Role)
def assign_permissions_to_role(
    role_id: UUID,
    permission_ids: List[UUID],
    db: Session = Depends(get_db)
):
    """Assign permissions to a role"""
    role = crud_roles.assign_permissions_to_role(
        db,
        role_id=role_id,
        permission_ids=permission_ids
    )
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Role not found"
        )
    return role


@router.delete("/roles/{role_id}/permissions", response_model=Role)
def remove_permissions_from_role(
    role_id: UUID,
    permission_ids: List[UUID],
    db: Session = Depends(get_db)
):
    """Remove permissions from a role"""
    role = crud_roles.remove_permissions_from_role(
        db,
        role_id=role_id,
        permission_ids=permission_ids
    )
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Role not found"
        )
    return role
