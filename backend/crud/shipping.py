from typing import Any, Dict, Optional, Union, List
from uuid import uuid4
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from fastapi import HTTPException, status

from models.shipping import ShippingCarrier, ShippingService
from schemas.shipping import (
    ShippingCarrierCreate, ShippingCarrierUpdate,
    ShippingServiceCreate, ShippingServiceUpdate
)
from crud.base import CRUDBase

class CRUDShippingCarrier(CRUDBase[ShippingCarrier, ShippingCarrierCreate, ShippingCarrierUpdate]):
    def get(self, db: Session, id: Any) -> Optional[ShippingCarrier]:
        try:
            from uuid import UUID
            # Convert string ID to UUID for SQLite
            if isinstance(id, str):
                id = UUID(id)
            return super().get(db, id=id)
        except SQLAlchemyError as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def get_multi(self, db: Session, *, skip: int = 0, limit: int = 100) -> list[ShippingCarrier]:
        try:
            return super().get_multi(db, skip=skip, limit=limit)
        except SQLAlchemyError as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def create(self, db: Session, *, obj_in: ShippingCarrierCreate) -> ShippingCarrier:
        try:
            obj_in_data = obj_in.model_dump()
            obj_in_data['id'] = uuid4()  # Generate UUID for SQLite
            db_obj = ShippingCarrier(**obj_in_data)
            db.add(db_obj)
            db.commit()
            db.refresh(db_obj)
            return db_obj
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Failed to create carrier: {str(e)}"
            )

    def update(self, db: Session, *, db_obj: ShippingCarrier, obj_in: Union[ShippingCarrierUpdate, Dict[str, Any]]) -> ShippingCarrier:
        try:
            return super().update(db, db_obj=db_obj, obj_in=obj_in)
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def remove(self, db: Session, *, id: int) -> ShippingCarrier:
        try:
            from uuid import UUID
            # Convert string ID to UUID for SQLite
            if isinstance(id, str):
                id = UUID(id)
            return super().remove(db, id=id)
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )
    
    def bulk_create(self, db: Session, *, objs_in: List[ShippingCarrierCreate]) -> List[ShippingCarrier]:
        """Create multiple shipping carriers at once"""
        try:
            db_objs = []
            for obj_in in objs_in:
                obj_in_data = obj_in.model_dump()
                obj_in_data['id'] = uuid4()  # Generate UUID for SQLite
                db_obj = ShippingCarrier(**obj_in_data)
                db_objs.append(db_obj)
            
            db.add_all(db_objs)
            db.commit()
            for db_obj in db_objs:
                db.refresh(db_obj)
            return db_objs
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Failed to bulk create carriers: {str(e)}"
            )
    
    def bulk_update(self, db: Session, *, objs_in: List[Dict[str, Any]]) -> List[ShippingCarrier]:
        """Update multiple shipping carriers at once"""
        try:
            from uuid import UUID
            db_objs = []
            for obj_in in objs_in:
                # Convert string ID to UUID
                carrier_id = obj_in.get('id')
                if isinstance(carrier_id, str):
                    carrier_id = UUID(carrier_id)
                
                db_obj = db.query(ShippingCarrier).filter(ShippingCarrier.id == carrier_id).first()
                if db_obj:
                    for key, value in obj_in.items():
                        if key != 'id' and hasattr(db_obj, key):
                            setattr(db_obj, key, value)
                    db_objs.append(db_obj)
            
            db.commit()
            for db_obj in db_objs:
                db.refresh(db_obj)
            return db_objs
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Failed to bulk update carriers: {str(e)}"
            )
    
    def bulk_delete(self, db: Session, *, ids: List[Any]) -> int:
        """Delete multiple shipping carriers by their IDs"""
        try:
            from uuid import UUID
            # Convert string IDs to UUIDs
            uuid_ids = [UUID(id) if isinstance(id, str) else id for id in ids]
            count = db.query(ShippingCarrier).filter(ShippingCarrier.id.in_(uuid_ids)).delete(synchronize_session=False)
            db.commit()
            return count
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Failed to bulk delete carriers: {str(e)}"
            )

shipping_carrier = CRUDShippingCarrier(ShippingCarrier)

class CRUDShippingService(CRUDBase[ShippingService, ShippingServiceCreate, ShippingServiceUpdate]):
    def get(self, db: Session, id: Any) -> Optional[ShippingService]:
        try:
            from uuid import UUID
            # Convert string ID to UUID for SQLite
            if isinstance(id, str):
                id = UUID(id)
            return super().get(db, id=id)
        except SQLAlchemyError as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def get_multi(self, db: Session, *, skip: int = 0, limit: int = 100) -> list[ShippingService]:
        try:
            return super().get_multi(db, skip=skip, limit=limit)
        except SQLAlchemyError as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def create(self, db: Session, *, obj_in: ShippingServiceCreate) -> ShippingService:
        try:
            obj_in_data = obj_in.model_dump()
            obj_in_data['id'] = uuid4()  # Generate UUID for SQLite
            # Convert carrier_id to UUID if it's a string
            if isinstance(obj_in_data.get('carrier_id'), str):
                from uuid import UUID
                obj_in_data['carrier_id'] = UUID(obj_in_data['carrier_id'])
            db_obj = ShippingService(**obj_in_data)
            db.add(db_obj)
            db.commit()
            db.refresh(db_obj)
            return db_obj
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Failed to create service: {str(e)}"
            )

    def update(self, db: Session, *, db_obj: ShippingService, obj_in: Union[ShippingServiceUpdate, Dict[str, Any]]) -> ShippingService:
        try:
            return super().update(db, db_obj=db_obj, obj_in=obj_in)
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def remove(self, db: Session, *, id: int) -> ShippingService:
        try:
            from uuid import UUID
            # Convert string ID to UUID for SQLite
            if isinstance(id, str):
                id = UUID(id)
            return super().remove(db, id=id)
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )
    
    def bulk_create(self, db: Session, *, objs_in: List[ShippingServiceCreate]) -> List[ShippingService]:
        """Create multiple shipping services at once"""
        try:
            from uuid import UUID
            db_objs = []
            for obj_in in objs_in:
                obj_in_data = obj_in.model_dump()
                obj_in_data['id'] = uuid4()  # Generate UUID for SQLite
                # Convert carrier_id to UUID if it's a string
                if isinstance(obj_in_data.get('carrier_id'), str):
                    obj_in_data['carrier_id'] = UUID(obj_in_data['carrier_id'])
                db_obj = ShippingService(**obj_in_data)
                db_objs.append(db_obj)
            
            db.add_all(db_objs)
            db.commit()
            for db_obj in db_objs:
                db.refresh(db_obj)
            return db_objs
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Failed to bulk create services: {str(e)}"
            )
    
    def bulk_update(self, db: Session, *, objs_in: List[Dict[str, Any]]) -> List[ShippingService]:
        """Update multiple shipping services at once"""
        try:
            from uuid import UUID
            db_objs = []
            for obj_in in objs_in:
                # Convert string IDs to UUIDs
                service_id = obj_in.get('id')
                if isinstance(service_id, str):
                    service_id = UUID(service_id)
                
                db_obj = db.query(ShippingService).filter(ShippingService.id == service_id).first()
                if db_obj:
                    for key, value in obj_in.items():
                        if key != 'id' and hasattr(db_obj, key):
                            # Convert carrier_id if needed
                            if key == 'carrier_id' and isinstance(value, str):
                                value = UUID(value)
                            setattr(db_obj, key, value)
                    db_objs.append(db_obj)
            
            db.commit()
            for db_obj in db_objs:
                db.refresh(db_obj)
            return db_objs
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Failed to bulk update services: {str(e)}"
            )
    
    def bulk_delete(self, db: Session, *, ids: List[Any]) -> int:
        """Delete multiple shipping services by their IDs"""
        try:
            from uuid import UUID
            # Convert string IDs to UUIDs
            uuid_ids = [UUID(id) if isinstance(id, str) else id for id in ids]
            count = db.query(ShippingService).filter(ShippingService.id.in_(uuid_ids)).delete(synchronize_session=False)
            db.commit()
            return count
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Failed to bulk delete services: {str(e)}"
            )

shipping_service = CRUDShippingService(ShippingService)
