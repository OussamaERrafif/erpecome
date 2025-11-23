from typing import Any, Dict, Optional, Union, List
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from fastapi import HTTPException, status

from models.products import Category, Product
from schemas.products import (
    CategoryCreate, CategoryUpdate,
    ProductCreate, ProductUpdate
)
from crud.base import CRUDBase

class CRUDCategory(CRUDBase[Category, CategoryCreate, CategoryUpdate]):
    def get_by_slug(self, db: Session, *, slug: str) -> Optional[Category]:
        return db.query(Category).filter(Category.slug == slug).first()

    def create(self, db: Session, *, obj_in: CategoryCreate) -> Category:
        try:
            return super().create(db, obj_in=obj_in)
        except IntegrityError as e:
            db.rollback()
            if "slug" in str(e).lower():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Category slug already exists"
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

    def bulk_create(self, db: Session, *, objs_in: List[CategoryCreate]) -> List[Category]:
        try:
            return super().bulk_create(db, objs_in=objs_in)
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def bulk_update(self, db: Session, *, objs_in: List[Dict[str, Any]]) -> List[Category]:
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

category = CRUDCategory(Category)

class CRUDProduct(CRUDBase[Product, ProductCreate, ProductUpdate]):
    def get_by_slug(self, db: Session, *, slug: str) -> Optional[Product]:
        return db.query(Product).filter(Product.slug == slug).first()

    def get_by_sku(self, db: Session, *, sku: str) -> Optional[Product]:
        return db.query(Product).filter(Product.sku == sku).first()

    def create(self, db: Session, *, obj_in: ProductCreate) -> Product:
        try:
            return super().create(db, obj_in=obj_in)
        except IntegrityError as e:
            db.rollback()
            if "slug" in str(e).lower():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Product slug already exists"
                )
            elif "sku" in str(e).lower():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Product SKU already exists"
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

    def bulk_create(self, db: Session, *, objs_in: List[ProductCreate]) -> List[Product]:
        try:
            return super().bulk_create(db, objs_in=objs_in)
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def bulk_update(self, db: Session, *, objs_in: List[Dict[str, Any]]) -> List[Product]:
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

product = CRUDProduct(Product)