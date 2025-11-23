from typing import List, Any, Dict
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from database import get_db
from schemas.shipments import (
    Shipment,
    ShipmentCreate,
    ShipmentUpdate
)
from crud.shipments import shipment

router = APIRouter()

@router.get("/shipments/", response_model=List[Shipment])
def read_shipments(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
) -> Any:
    """
    Retrieve shipments.
    """
    shipments = shipment.get_multi(db, skip=skip, limit=limit)
    return shipments

@router.post("/shipments/", response_model=Shipment)
def create_shipment(
    *,
    db: Session = Depends(get_db),
    shipment_in: ShipmentCreate
) -> Any:
    """
    Create new shipment.
    """
    shipment_obj = shipment.create(db, obj_in=shipment_in)
    return shipment_obj

# Bulk operations for Shipment
@router.post("/shipments/bulk", response_model=List[Shipment])
def bulk_create_shipments(
    *,
    db: Session = Depends(get_db),
    shipments_in: List[ShipmentCreate]
) -> Any:
    """
    Create multiple shipments at once.
    """
    return shipment.bulk_create(db, objs_in=shipments_in)

@router.put("/shipments/bulk", response_model=List[Shipment])
def bulk_update_shipments(
    *,
    db: Session = Depends(get_db),
    shipments_in: List[Dict[str, Any]]
) -> Any:
    """
    Update multiple shipments at once. Each object must contain 'id' field.
    """
    return shipment.bulk_update(db, objs_in=shipments_in)

@router.delete("/shipments/bulk")
def bulk_delete_shipments(
    *,
    db: Session = Depends(get_db),
    ids: List[str] = Query(...)
) -> Any:
    """
    Delete multiple shipments by their IDs.
    """
    count = shipment.bulk_delete(db, ids=ids)
    return {"deleted_count": count}

@router.get("/shipments/{shipment_id}", response_model=Shipment)
def read_shipment(
    *,
    db: Session = Depends(get_db),
    shipment_id: str
) -> Any:
    """
    Get shipment by ID.
    """
    shipment_obj = shipment.get(db, id=shipment_id)
    if not shipment_obj:
        raise HTTPException(status_code=404, detail="Shipment not found")
    return shipment_obj

@router.put("/shipments/{shipment_id}", response_model=Shipment)
def update_shipment(
    *,
    db: Session = Depends(get_db),
    shipment_id: str,
    shipment_in: ShipmentUpdate
) -> Any:
    """
    Update a shipment.
    """
    shipment_obj = shipment.get(db, id=shipment_id)
    if not shipment_obj:
        raise HTTPException(status_code=404, detail="Shipment not found")
    shipment_obj = shipment.update(db, db_obj=shipment_obj, obj_in=shipment_in)
    return shipment_obj

@router.delete("/shipments/{shipment_id}", response_model=Shipment)
def delete_shipment(
    *,
    db: Session = Depends(get_db),
    shipment_id: str
) -> Any:
    """
    Delete a shipment.
    """
    shipment_obj = shipment.get(db, id=shipment_id)
    if not shipment_obj:
        raise HTTPException(status_code=404, detail="Shipment not found")
    shipment_obj = shipment.remove(db, id=shipment_id)
    return shipment_obj
