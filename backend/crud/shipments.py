from typing import Any, Dict, Optional, Union, List
from uuid import uuid4, UUID
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from fastapi import HTTPException, status

from models.shipments import Shipment
from schemas.shipments import ShipmentCreate, ShipmentUpdate
from crud.base import CRUDBase

class CRUDShipment(CRUDBase[Shipment, ShipmentCreate, ShipmentUpdate]):
    def get(self, db: Session, id: Any) -> Optional[Shipment]:
        try:
            # Convert string ID to UUID for SQLite
            if isinstance(id, str):
                id = UUID(id)
            return super().get(db, id=id)
        except SQLAlchemyError as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def get_multi(self, db: Session, *, skip: int = 0, limit: int = 100) -> list[Shipment]:
        try:
            return super().get_multi(db, skip=skip, limit=limit)
        except SQLAlchemyError as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def create(self, db: Session, *, obj_in: ShipmentCreate) -> Shipment:
        try:
            obj_in_data = obj_in.model_dump()
            obj_in_data['id'] = uuid4()  # Generate UUID for SQLite
            # Convert foreign key UUIDs from string to UUID
            for fk in ['route_id', 'carrier_id', 'service_id']:
                if fk in obj_in_data and isinstance(obj_in_data[fk], str):
                    obj_in_data[fk] = UUID(obj_in_data[fk])
            db_obj = Shipment(**obj_in_data)
            db.add(db_obj)
            db.commit()
            db.refresh(db_obj)
            return db_obj
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Failed to create shipment: {str(e)}"
            )

    def update(self, db: Session, *, db_obj: Shipment, obj_in: Union[ShipmentUpdate, Dict[str, Any]]) -> Shipment:
        try:
            return super().update(db, db_obj=db_obj, obj_in=obj_in)
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def remove(self, db: Session, *, id: int) -> Shipment:
        try:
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

    def bulk_create(self, db: Session, *, objs_in: List[ShipmentCreate]) -> List[Shipment]:
        try:
            db_objs = []
            for obj_in in objs_in:
                obj_in_data = obj_in.model_dump()
                obj_in_data['id'] = uuid4()  # Generate UUID for SQLite
                # Convert foreign key UUIDs from string to UUID
                for fk in ['route_id', 'carrier_id', 'service_id']:
                    if fk in obj_in_data and isinstance(obj_in_data[fk], str):
                        obj_in_data[fk] = UUID(obj_in_data[fk])
                db_obj = Shipment(**obj_in_data)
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
                detail=f"Failed to bulk create shipments: {str(e)}"
            )

    def bulk_update(self, db: Session, *, objs_in: List[Dict[str, Any]]) -> List[Shipment]:
        try:
            db_objs = []
            for obj_in in objs_in:
                # Convert string IDs to UUIDs
                shipment_id = obj_in.get('id')
                if isinstance(shipment_id, str):
                    shipment_id = UUID(shipment_id)
                
                db_obj = db.query(Shipment).filter(Shipment.id == shipment_id).first()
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
                detail=f"Failed to bulk update shipments: {str(e)}"
            )

    def bulk_delete(self, db: Session, *, ids: List[Any]) -> int:
        try:
            # Convert string IDs to UUIDs
            uuid_ids = [UUID(id) if isinstance(id, str) else id for id in ids]
            count = db.query(Shipment).filter(Shipment.id.in_(uuid_ids)).delete(synchronize_session=False)
            db.commit()
            return count
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Failed to bulk delete shipments: {str(e)}"
            )

shipment = CRUDShipment(Shipment)
