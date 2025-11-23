from typing import Any, Dict, Optional, Union, List
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from fastapi import HTTPException, status

from models.cart import Cart, CartItem
from schemas.cart import CartCreate, CartUpdate, CartItemCreate, CartItemUpdate
from crud.base import CRUDBase

class CRUDCart(CRUDBase[Cart, CartCreate, CartUpdate]):
    def get(self, db: Session, id: Any) -> Optional[Cart]:
        try:
            return super().get(db, id=id)
        except SQLAlchemyError as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def get_multi(self, db: Session, *, skip: int = 0, limit: int = 100) -> list[Cart]:
        try:
            return super().get_multi(db, skip=skip, limit=limit)
        except SQLAlchemyError as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def create(self, db: Session, *, obj_in: CartCreate) -> Cart:
        try:
            return super().create(db, obj_in=obj_in)
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def update(self, db: Session, *, db_obj: Cart, obj_in: Union[CartUpdate, Dict[str, Any]]) -> Cart:
        try:
            return super().update(db, db_obj=db_obj, obj_in=obj_in)
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def remove(self, db: Session, *, id: int) -> Cart:
        try:
            return super().remove(db, id=id)
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def bulk_create(self, db: Session, *, objs_in: List[CartCreate]) -> List[Cart]:
        try:
            return super().bulk_create(db, objs_in=objs_in)
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def bulk_update(self, db: Session, *, objs_in: List[Dict[str, Any]]) -> List[Cart]:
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

cart = CRUDCart(Cart)

class CRUDCartItem(CRUDBase[CartItem, CartItemCreate, CartItemUpdate]):
    def get(self, db: Session, id: Any) -> Optional[CartItem]:
        try:
            return super().get(db, id=id)
        except SQLAlchemyError as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def get_multi(self, db: Session, *, skip: int = 0, limit: int = 100) -> list[CartItem]:
        try:
            return super().get_multi(db, skip=skip, limit=limit)
        except SQLAlchemyError as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def create(self, db: Session, *, obj_in: CartItemCreate) -> CartItem:
        try:
            return super().create(db, obj_in=obj_in)
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def update(self, db: Session, *, db_obj: CartItem, obj_in: Union[CartItemUpdate, Dict[str, Any]]) -> CartItem:
        try:
            return super().update(db, db_obj=db_obj, obj_in=obj_in)
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def remove(self, db: Session, *, id: int) -> CartItem:
        try:
            return super().remove(db, id=id)
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

cart_item = CRUDCartItem(CartItem)
