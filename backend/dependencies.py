from typing import Generator, Optional
from sqlalchemy.orm import Session
from fastapi import Depends, HTTPException, status, Header
from database import get_db


# Database dependency
def get_database() -> Generator[Session, None, None]:
    """Dependency for getting database session"""
    db = get_db()
    try:
        yield next(db)
    finally:
        pass


# Authentication dependencies (example structure)
async def get_current_user(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_database)
):
    """
    Dependency to get current authenticated user.
    This is a placeholder - implement your actual authentication logic.
    """
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # TODO: Implement actual token validation
    # For now, this is just a placeholder
    # You would typically:
    # 1. Extract token from authorization header
    # 2. Verify token (JWT, OAuth, etc.)
    # 3. Get user from database
    # 4. Return user object
    
    return {"user_id": 1, "username": "example_user"}


async def get_current_active_user(
    current_user: dict = Depends(get_current_user)
):
    """Dependency to get current active user"""
    # Add logic to check if user is active
    if not current_user.get("is_active", True):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
    return current_user


async def require_admin(
    current_user: dict = Depends(get_current_active_user)
):
    """Dependency to require admin privileges"""
    if not current_user.get("is_admin", False):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough privileges"
        )
    return current_user


# Pagination dependencies
def get_pagination_params(
    skip: int = 0,
    limit: int = 100
):
    """Common pagination parameters"""
    if skip < 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Skip parameter must be non-negative"
        )
    if limit <= 0 or limit > 1000:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Limit must be between 1 and 1000"
        )
    return {"skip": skip, "limit": limit}


# Search and filter dependencies
def get_search_params(
    q: Optional[str] = None,
    sort_by: Optional[str] = None,
    order: str = "asc"
):
    """Common search and sorting parameters"""
    if order not in ["asc", "desc"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Order must be 'asc' or 'desc'"
        )
    return {"q": q, "sort_by": sort_by, "order": order}
