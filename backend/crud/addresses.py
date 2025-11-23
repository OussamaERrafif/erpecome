from typing import Any, Dict, Optional, Union, List
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from fastapi import HTTPException, status

from models.addresses import Address
from schemas.addresses import AddressCreate, AddressUpdate
from crud.base import CRUDBase

class CRUDAddress(CRUDBase[Address, AddressCreate, AddressUpdate]):
    def create(self, db: Session, *, obj_in: AddressCreate) -> Address:
        try:
            return super().create(db, obj_in=obj_in)
        except IntegrityError as e:
            db.rollback()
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

    def update(self, db: Session, *, db_obj: Address, obj_in: Union[AddressUpdate, Dict[str, Any]]) -> Address:
        try:
            return super().update(db, db_obj=db_obj, obj_in=obj_in)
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

    def remove(self, db: Session, *, id: str) -> Address:
        try:
            return super().remove(db, id=id)
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def bulk_create(self, db: Session, *, objs_in: List[AddressCreate]) -> List[Address]:
        try:
            return super().bulk_create(db, objs_in=objs_in)
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def bulk_update(self, db: Session, *, objs_in: List[Dict[str, Any]]) -> List[Address]:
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

address = CRUDAddress(Address)
