from typing import Any, Dict, Optional, Union, List
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from fastapi import HTTPException, status
from datetime import datetime

from models.orders import Order, OrderItem
from schemas.orders import (
    OrderCreate, OrderUpdate,
    OrderItemCreate, OrderItemUpdate
)
from crud.base import CRUDBase

class CRUDOrder(CRUDBase[Order, OrderCreate, OrderUpdate]):
    def get(self, db: Session, id: Any) -> Optional[Order]:
        # Convert UUID to string for SQLite compatibility
        return db.query(self.model).filter(self.model.id == str(id)).first()
    
    def get_by_order_number(self, db: Session, *, order_number: str) -> Optional[Order]:
        return db.query(Order).filter(Order.order_number == order_number).first()

    def create(self, db: Session, *, obj_in: OrderCreate) -> Order:
        try:
            obj_in_data = obj_in.model_dump()
            # Set timestamps that are required but not in schema
            now = datetime.utcnow()
            obj_in_data["order_date"] = now
            obj_in_data["status_updated_at"] = now
            
            db_obj = self.model(**obj_in_data)
            db.add(db_obj)
            db.commit()
            db.refresh(db_obj)
            return db_obj
        except IntegrityError as e:
            db.rollback()
            if "order_number" in str(e).lower():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Order number already exists"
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
    
    def bulk_create(self, db: Session, *, objs_in: List[OrderCreate]) -> List[Order]:
        """Create multiple orders with automatic timestamp setting"""
        try:
            db_objs = []
            now = datetime.utcnow()
            for obj_in in objs_in:
                obj_in_data = obj_in.model_dump()
                # Set timestamps for each order
                obj_in_data["order_date"] = now
                obj_in_data["status_updated_at"] = now
                db_obj = self.model(**obj_in_data)
                db_objs.append(db_obj)
            
            db.add_all(db_objs)
            db.commit()
            for db_obj in db_objs:
                db.refresh(db_obj)
            return db_objs
        except IntegrityError as e:
            db.rollback()
            if "order_number" in str(e).lower():
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="One or more order numbers already exist"
                )
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Database integrity error"
            )
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )
    
    def update(self, db: Session, *, db_obj: Order, obj_in: Union[OrderUpdate, Dict[str, Any]]) -> Order:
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
    
    def remove(self, db: Session, *, id: str) -> Order:
        try:
            # Convert UUID to string for SQLite compatibility
            obj = db.query(self.model).filter(self.model.id == str(id)).first()
            if obj:
                db.delete(obj)
                db.commit()
            return obj
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

class CRUDOrderItem(CRUDBase[OrderItem, OrderItemCreate, OrderItemUpdate]):
    def get(self, db: Session, id: Any) -> Optional[OrderItem]:
        # Convert UUID to string for SQLite compatibility
        return db.query(self.model).filter(self.model.id == str(id)).first()
    
    def remove(self, db: Session, *, id: str) -> OrderItem:
        try:
            # Convert UUID to string for SQLite compatibility
            obj = db.query(self.model).filter(self.model.id == str(id)).first()
            if obj:
                db.delete(obj)
                db.commit()
            return obj
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )
    
    def update(self, db: Session, *, db_obj: OrderItem, obj_in: Union[OrderItemUpdate, Dict[str, Any]]) -> OrderItem:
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

# Instantiate CRUD objects
order = CRUDOrder(Order)
order_item = CRUDOrderItem(OrderItem)

order = CRUDOrder(Order)
order_item = CRUDOrderItem(OrderItem)