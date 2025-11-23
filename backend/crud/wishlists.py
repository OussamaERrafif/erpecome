from typing import Any, Dict, Optional, Union, List
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from fastapi import HTTPException, status

from models.wishlists import Wishlist, WishlistItem, WishlistShare
from schemas.wishlists import (
    WishlistCreate, WishlistUpdate,
    WishlistItemCreate, WishlistItemUpdate,
    WishlistShareCreate, WishlistShareUpdate
)
from crud.base import CRUDBase

class CRUDWishlist(CRUDBase[Wishlist, WishlistCreate, WishlistUpdate]):
    def get(self, db: Session, id: Any) -> Optional[Wishlist]:
        try:
            return super().get(db, id=id)
        except SQLAlchemyError as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def get_multi(self, db: Session, *, skip: int = 0, limit: int = 100) -> list[Wishlist]:
        try:
            return super().get_multi(db, skip=skip, limit=limit)
        except SQLAlchemyError as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def create(self, db: Session, *, obj_in: WishlistCreate) -> Wishlist:
        try:
            return super().create(db, obj_in=obj_in)
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def update(self, db: Session, *, db_obj: Wishlist, obj_in: Union[WishlistUpdate, Dict[str, Any]]) -> Wishlist:
        try:
            return super().update(db, db_obj=db_obj, obj_in=obj_in)
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def remove(self, db: Session, *, id: int) -> Wishlist:
        try:
            return super().remove(db, id=id)
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def bulk_create(self, db: Session, *, objs_in: List[WishlistCreate]) -> List[Wishlist]:
        try:
            return super().bulk_create(db, objs_in=objs_in)
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def bulk_update(self, db: Session, *, objs_in: List[Dict[str, Any]]) -> List[Wishlist]:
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

wishlist = CRUDWishlist(Wishlist)

class CRUDWishlistItem(CRUDBase[WishlistItem, WishlistItemCreate, WishlistItemUpdate]):
    def get(self, db: Session, id: Any) -> Optional[WishlistItem]:
        try:
            return super().get(db, id=id)
        except SQLAlchemyError as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def get_multi(self, db: Session, *, skip: int = 0, limit: int = 100) -> list[WishlistItem]:
        try:
            return super().get_multi(db, skip=skip, limit=limit)
        except SQLAlchemyError as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def create(self, db: Session, *, obj_in: WishlistItemCreate) -> WishlistItem:
        try:
            return super().create(db, obj_in=obj_in)
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def update(self, db: Session, *, db_obj: WishlistItem, obj_in: Union[WishlistItemUpdate, Dict[str, Any]]) -> WishlistItem:
        try:
            return super().update(db, db_obj=db_obj, obj_in=obj_in)
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def remove(self, db: Session, *, id: int) -> WishlistItem:
        try:
            return super().remove(db, id=id)
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

wishlist_item = CRUDWishlistItem(WishlistItem)

class CRUDWishlistShare(CRUDBase[WishlistShare, WishlistShareCreate, WishlistShareUpdate]):
    def get(self, db: Session, id: Any) -> Optional[WishlistShare]:
        try:
            return super().get(db, id=id)
        except SQLAlchemyError as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def get_multi(self, db: Session, *, skip: int = 0, limit: int = 100) -> list[WishlistShare]:
        try:
            return super().get_multi(db, skip=skip, limit=limit)
        except SQLAlchemyError as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def create(self, db: Session, *, obj_in: WishlistShareCreate) -> WishlistShare:
        try:
            return super().create(db, obj_in=obj_in)
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def update(self, db: Session, *, db_obj: WishlistShare, obj_in: Union[WishlistShareUpdate, Dict[str, Any]]) -> WishlistShare:
        try:
            return super().update(db, db_obj=db_obj, obj_in=obj_in)
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def remove(self, db: Session, *, id: int) -> WishlistShare:
        try:
            return super().remove(db, id=id)
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

wishlist_share = CRUDWishlistShare(WishlistShare)
