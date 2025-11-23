from typing import Any, Dict, Optional, Union, List
from uuid import UUID
from sqlalchemy.orm import Session, selectinload
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from fastapi import HTTPException, status

from models.users import User, UserVerification as UserVerificationModel, UserSession as UserSessionModel
from models.roles import Role
from schemas.users import (
    UserCreate, UserUpdate,
    UserVerificationCreate, UserVerification as UserVerificationSchema,
    UserSessionCreate, UserSessionUpdate
)
from crud.base import CRUDBase

class CRUDUser(CRUDBase[User, UserCreate, UserUpdate]):
    def get_by_email(self, db: Session, *, email: str) -> Optional[User]:
        return db.query(User).filter(User.email == email).first()

    def create(self, db: Session, *, obj_in: UserCreate) -> User:
        try:
            # Hash password here if needed
            obj_in_data = obj_in.model_dump(exclude={'role_ids', 'password'})
            # For now, just use a simple hash (in production, use proper password hashing like bcrypt)
            if hasattr(obj_in, 'password') and obj_in.password:
                import hashlib
                obj_in_data['password_hash'] = hashlib.sha256(obj_in.password.encode()).hexdigest()
            
            db_obj = User(**obj_in_data)
            
            # Add roles if provided
            if obj_in.role_ids:
                # Convert UUIDs to strings for SQLite compatibility
                role_id_strs = [str(rid) for rid in obj_in.role_ids]
                roles = db.query(Role).filter(Role.id.in_(role_id_strs)).all()
                db_obj.roles = roles
            
            db.add(db_obj)
            db.commit()
            
            # Explicitly load roles relationship
            db.refresh(db_obj)
            db_obj = db.query(User).options(selectinload(User.roles)).filter(User.id == db_obj.id).first()
            
            return db_obj
        except IntegrityError as e:
            db.rollback()
            if "email" in str(e).lower():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Email already registered"
                )
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Database integrity error"
            )
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def update(
        self, db: Session, *, db_obj: User, obj_in: Union[UserUpdate, Dict[str, Any]]
    ) -> User:
        try:
            if isinstance(obj_in, dict):
                update_data = obj_in
            else:
                update_data = obj_in.model_dump(exclude_unset=True)
            
            # Handle role updates separately
            role_ids = update_data.pop('role_ids', None)
            
            # Update other fields
            result = super().update(db, db_obj=db_obj, obj_in=update_data)
            
            # Update roles if provided
            if role_ids is not None:
                roles = db.query(Role).filter(Role.id.in_(role_ids)).all()
                db_obj.roles = roles
                db.commit()
                db.refresh(db_obj)
            
            return result
        except IntegrityError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Update would violate database constraints"
            )
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def remove(self, db: Session, *, id: str) -> User:
        try:
            return super().remove(db, id=id)
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def authenticate(self, db: Session, *, email: str, password: str) -> Optional[User]:
        user = self.get_by_email(db, email=email)
        if not user:
            return None
        # if not verify_password(password, user.password_hash):
        #     return None
        return user

class CRUDUserVerification(CRUDBase[UserVerificationModel, UserVerificationCreate, Dict[str, Any]]):
    def get_by_user_and_type(
        self, db: Session, *, user_id: str, verification_type: str
    ) -> Optional[UserVerificationModel]:
        return db.query(UserVerificationModel).filter(
            UserVerificationModel.user_id == user_id,
            UserVerificationModel.verification_type == verification_type
        ).first()

    def create(self, db: Session, *, obj_in: UserVerificationCreate) -> UserVerificationModel:
        try:
            return super().create(db, obj_in=obj_in)
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

class CRUDUserSession(CRUDBase[UserSessionModel, UserSessionCreate, UserSessionUpdate]):
    def get_by_token(self, db: Session, *, token: str) -> Optional[UserSessionModel]:
        return db.query(UserSessionModel).filter(UserSessionModel.session_token == token).first()

    def create(self, db: Session, *, obj_in: UserSessionCreate) -> UserSessionModel:
        try:
            return super().create(db, obj_in=obj_in)
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def update(
        self, db: Session, *, db_obj: UserSessionModel, obj_in: Union[UserSessionUpdate, Dict[str, Any]]
    ) -> UserSessionModel:
        try:
            return super().update(db, db_obj=db_obj, obj_in=obj_in)
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def bulk_create(self, db: Session, *, objs_in: List[UserCreate]) -> List[User]:
        try:
            return super().bulk_create(db, objs_in=objs_in)
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def bulk_update(self, db: Session, *, objs_in: List[Dict[str, Any]]) -> List[User]:
        try:
            return super().bulk_update(db, objs_in=objs_in)
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def bulk_delete(self, db: Session, *, ids: List[Any]) -> int:
        try:
            return super().bulk_delete(db, ids=ids)
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

user = CRUDUser(User)
user_verification = CRUDUserVerification(UserVerificationModel)
user_session = CRUDUserSession(UserSessionModel)


# Helper functions for role management

def assign_roles_to_user(db: Session, user_id: UUID, role_ids: List[UUID]) -> Optional[User]:
    """Assign roles to a user"""
    user_obj = db.query(User).filter(User.id == user_id).first()
    if not user_obj:
        return None
    
    roles = db.query(Role).filter(Role.id.in_(role_ids)).all()
    user_obj.roles = roles
    
    db.commit()
    db.refresh(user_obj)
    return user_obj


def add_role_to_user(db: Session, user_id: UUID, role_id: UUID) -> Optional[User]:
    """Add a single role to a user"""
    user_obj = db.query(User).filter(User.id == user_id).first()
    if not user_obj:
        return None
    
    role = db.query(Role).filter(Role.id == role_id).first()
    if not role:
        return None
    
    if role not in user_obj.roles:
        user_obj.roles.append(role)
        db.commit()
        db.refresh(user_obj)
    
    return user_obj


def remove_role_from_user(db: Session, user_id: UUID, role_id: UUID) -> Optional[User]:
    """Remove a role from a user"""
    user_obj = db.query(User).filter(User.id == user_id).first()
    if not user_obj:
        return None
    
    user_obj.roles = [r for r in user_obj.roles if r.id != role_id]
    
    db.commit()
    db.refresh(user_obj)
    return user_obj


def get_user_permissions(db: Session, user_id: UUID) -> List[str]:
    """Get all permissions for a user based on their roles"""
    user_obj = db.query(User).filter(User.id == user_id).first()
    if not user_obj:
        return []
    
    permissions = set()
    for role in user_obj.roles:
        for permission in role.permissions:
            permissions.add(permission.name)
    
    return list(permissions)


def user_has_permission(db: Session, user_id: UUID, permission_name: str) -> bool:
    """Check if a user has a specific permission"""
    permissions = get_user_permissions(db, user_id)
    return permission_name in permissions
