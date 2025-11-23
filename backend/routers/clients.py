from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from database import get_db
from schemas.clients import (
    Client, ClientCreate, ClientUpdate,
    ClientLogin, ClientPasswordChange, ClientPasswordReset
)
from crud import clients as crud_clients

router = APIRouter()


@router.post("/clients", response_model=Client, status_code=status.HTTP_201_CREATED)
def create_client(
    client: ClientCreate,
    db: Session = Depends(get_db)
):
    """Register a new client"""
    # Check if email already exists
    existing = crud_clients.get_client_by_email(db, email=client.email)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    return crud_clients.create_client(db, client=client)


@router.get("/clients", response_model=List[Client])
def list_clients(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    is_active: Optional[bool] = None,
    is_verified: Optional[bool] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """List all clients with optional filters"""
    return crud_clients.get_clients(
        db,
        skip=skip,
        limit=limit,
        is_active=is_active,
        is_verified=is_verified,
        search=search
    )


@router.get("/clients/{client_id}", response_model=Client)
def get_client(
    client_id: UUID,
    db: Session = Depends(get_db)
):
    """Get a specific client by ID"""
    client = crud_clients.get_client(db, client_id=client_id)
    if not client:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Client not found"
        )
    return client


@router.put("/clients/{client_id}", response_model=Client)
def update_client(
    client_id: UUID,
    client_update: ClientUpdate,
    db: Session = Depends(get_db)
):
    """Update a client's information"""
    client = crud_clients.update_client(
        db,
        client_id=client_id,
        client_update=client_update
    )
    if not client:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Client not found"
        )
    return client


@router.delete("/clients/{client_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_client(
    client_id: UUID,
    db: Session = Depends(get_db)
):
    """Delete a client (soft delete)"""
    success = crud_clients.delete_client(db, client_id=client_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Client not found"
        )


@router.post("/clients/login", response_model=Client)
def login_client(
    login_data: ClientLogin,
    db: Session = Depends(get_db)
):
    """Client login"""
    client = crud_clients.get_client_by_email(db, email=login_data.email)
    if not client:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    
    # Check if account is locked
    if crud_clients.is_client_locked(db, client_id=client.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is temporarily locked. Please try again later."
        )
    
    # Verify password
    authenticated_client = crud_clients.verify_client_password(
        db,
        email=login_data.email,
        password=login_data.password
    )
    
    if not authenticated_client:
        # Increment failed login attempts
        crud_clients.increment_login_attempts(db, client_id=client.id)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    
    # Update last login
    crud_clients.update_last_login(db, client_id=authenticated_client.id)
    
    return authenticated_client


@router.post("/clients/{client_id}/change-password", response_model=Client)
def change_client_password(
    client_id: UUID,
    password_data: ClientPasswordChange,
    db: Session = Depends(get_db)
):
    """Change client password"""
    # Verify old password first
    client = crud_clients.get_client(db, client_id=client_id)
    if not client:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Client not found"
        )
    
    verified = crud_clients.verify_client_password(
        db,
        email=client.email,
        password=password_data.old_password
    )
    
    if not verified:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid old password"
        )
    
    # Update password
    updated_client = crud_clients.update_client_password(
        db,
        client_id=client_id,
        new_password=password_data.new_password
    )
    
    return updated_client


@router.post("/clients/{client_id}/unlock", response_model=Client)
def unlock_client_account(
    client_id: UUID,
    db: Session = Depends(get_db)
):
    """Unlock a locked client account (admin function)"""
    client = crud_clients.unlock_client_account(db, client_id=client_id)
    if not client:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Client not found"
        )
    return client


@router.get("/clients/{client_id}/is-locked")
def check_client_locked_status(
    client_id: UUID,
    db: Session = Depends(get_db)
):
    """Check if client account is locked"""
    is_locked = crud_clients.is_client_locked(db, client_id=client_id)
    return {"client_id": client_id, "is_locked": is_locked}
