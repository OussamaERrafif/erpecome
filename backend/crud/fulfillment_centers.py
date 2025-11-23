from typing import Any, Dict, Optional, Union, List
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from fastapi import HTTPException, status

from models.fulfillment_centers import FulfillmentCenter
from schemas.fulfillment_centers import FulfillmentCenterCreate, FulfillmentCenterUpdate
from crud.base import CRUDBase

class CRUDFulfillmentCenter(CRUDBase[FulfillmentCenter, FulfillmentCenterCreate, FulfillmentCenterUpdate]):
    def get(self, db: Session, id: Any) -> Optional[FulfillmentCenter]:
        try:
            return super().get(db, id=id)
        except SQLAlchemyError as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def get_multi(self, db: Session, *, skip: int = 0, limit: int = 100) -> list[FulfillmentCenter]:
        try:
            return super().get_multi(db, skip=skip, limit=limit)
        except SQLAlchemyError as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def create(self, db: Session, *, obj_in: FulfillmentCenterCreate) -> FulfillmentCenter:
        try:
            return super().create(db, obj_in=obj_in)
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def update(self, db: Session, *, db_obj: FulfillmentCenter, obj_in: Union[FulfillmentCenterUpdate, Dict[str, Any]]) -> FulfillmentCenter:
        try:
            return super().update(db, db_obj=db_obj, obj_in=obj_in)
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def remove(self, db: Session, *, id: int) -> FulfillmentCenter:
        try:
            return super().remove(db, id=id)
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

fulfillment_center = CRUDFulfillmentCenter(FulfillmentCenter)
