from typing import List, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from models.users import User, UserVerification, UserSession
from schemas.users import (
    User, UserCreate, UserUpdate,
    UserVerification, UserVerificationCreate,
    UserSession, UserSessionCreate, UserSessionUpdate
)
from crud.users import user, user_verification, user_session

router = APIRouter()

@router.get("/users/", response_model=List[User])
def read_users(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
) -> Any:
    """
    Retrieve users.
    """
    users = user.get_multi(db, skip=skip, limit=limit)
    return users

@router.post("/users/", response_model=User)
def create_user(
    *,
    db: Session = Depends(get_db),
    user_in: UserCreate
) -> Any:
    """
    Create new user.
    """
    user_obj = user.get_by_email(db, email=user_in.email)
    if user_obj:
        raise HTTPException(
            status_code=400,
            detail="The user with this email already exists in the system.",
        )
    user_obj = user.create(db, obj_in=user_in)
    return user_obj

@router.get("/users/{user_id}", response_model=User)
def read_user(
    *,
    db: Session = Depends(get_db),
    user_id: str
) -> Any:
    """
    Get user by ID.
    """
    user_obj = user.get(db, id=user_id)
    if not user_obj:
        raise HTTPException(status_code=404, detail="User not found")
    return user_obj

@router.put("/users/{user_id}", response_model=User)
def update_user(
    *,
    db: Session = Depends(get_db),
    user_id: str,
    user_in: UserUpdate
) -> Any:
    """
    Update a user.
    """
    user_obj = user.get(db, id=user_id)
    if not user_obj:
        raise HTTPException(status_code=404, detail="User not found")
    user_obj = user.update(db, db_obj=user_obj, obj_in=user_in)
    return user_obj

@router.delete("/users/{user_id}", response_model=User)
def delete_user(
    *,
    db: Session = Depends(get_db),
    user_id: str
) -> Any:
    """
    Delete a user.
    """
    user_obj = user.get(db, id=user_id)
    if not user_obj:
        raise HTTPException(status_code=404, detail="User not found")
    user_obj = user.remove(db, id=user_id)
    return user_obj

# User Verification endpoints
@router.post("/users/verifications/", response_model=UserVerification)
def create_user_verification(
    *,
    db: Session = Depends(get_db),
    verification_in: UserVerificationCreate
) -> Any:
    """
    Create user verification.
    """
    return user_verification.create(db, obj_in=verification_in)

@router.get("/users/verifications/{verification_id}", response_model=UserVerification)
def read_user_verification(
    *,
    db: Session = Depends(get_db),
    verification_id: str
) -> Any:
    """
    Get user verification by ID.
    """
    verification = user_verification.get(db, id=verification_id)
    if not verification:
        raise HTTPException(status_code=404, detail="Verification not found")
    return verification

# User Session endpoints
@router.post("/users/sessions/", response_model=UserSession)
def create_user_session(
    *,
    db: Session = Depends(get_db),
    session_in: UserSessionCreate
) -> Any:
    """
    Create user session.
    """
    return user_session.create(db, obj_in=session_in)

@router.get("/users/sessions/{session_id}", response_model=UserSession)
def read_user_session(
    *,
    db: Session = Depends(get_db),
    session_id: str
) -> Any:
    """
    Get user session by ID.
    """
    session = user_session.get(db, id=session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session

@router.put("/users/sessions/{session_id}", response_model=UserSession)
def update_user_session(
    *,
    db: Session = Depends(get_db),
    session_id: str,
    session_in: UserSessionUpdate
) -> Any:
    """
    Update user session.
    """
    session_obj = user_session.get(db, id=session_id)
    if not session_obj:
        raise HTTPException(status_code=404, detail="Session not found")
    session_obj = user_session.update(db, db_obj=session_obj, obj_in=session_in)
    return session_obj

# Bulk operations for User
@router.post("/users/bulk", response_model=List[User])
def bulk_create_users(
    *,
    db: Session = Depends(get_db),
    users_in: List[UserCreate]
) -> Any:
    """
    Create multiple users at once.
    """
    return user.bulk_create(db, objs_in=users_in)

@router.put("/users/bulk", response_model=List[User])
def bulk_update_users(
    *,
    db: Session = Depends(get_db),
    users_in: List[dict]
) -> Any:
    """
    Update multiple users at once. Each object must contain 'id' field.
    """
    return user.bulk_update(db, objs_in=users_in)

@router.delete("/users/bulk")
def bulk_delete_users(
    *,
    db: Session = Depends(get_db),
    ids: List[str]
) -> Any:
    """
    Delete multiple users by their IDs.
    """
    count = user.bulk_delete(db, ids=ids)
    return {"deleted_count": count}
