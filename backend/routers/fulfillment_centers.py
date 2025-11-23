from typing import List, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from schemas.fulfillment_centers import (
    FulfillmentCenter as FulfillmentCenterSchema,
    FulfillmentCenterCreate,
    FulfillmentCenterUpdate
)
from schemas.fulfillment_centers import FulfillmentCenter, FulfillmentCenterCreate, FulfillmentCenterUpdate
from crud.fulfillment_centers import fulfillment_center

router = APIRouter()

@router.get("/fulfillment-centers/", response_model=List[FulfillmentCenterSchema])
@router.get("/fulfillment-centers/", response_model=List[FulfillmentCenter])
def read_fulfillment_centers(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
) -> Any:
    """
    Retrieve fulfillment centers.
    """
    centers = fulfillment_center.get_multi(db, skip=skip, limit=limit)
    return centers

@router.post("/fulfillment-centers/", response_model=FulfillmentCenterSchema)
@router.post("/fulfillment-centers/", response_model=FulfillmentCenter)
def create_fulfillment_center(
    *,
    db: Session = Depends(get_db),
    center_in: FulfillmentCenterCreate
) -> Any:
    """
    Create new fulfillment center.
    """
    center_obj = fulfillment_center.create(db, obj_in=center_in)
    return center_obj

@router.get("/fulfillment-centers/{center_id}", response_model=FulfillmentCenterSchema)
@router.get("/fulfillment-centers/{center_id}", response_model=FulfillmentCenter)
def read_fulfillment_center(
    *,
    db: Session = Depends(get_db),
    center_id: str
) -> Any:
    """
    Get fulfillment center by ID.
    """
    center_obj = fulfillment_center.get(db, id=center_id)
    if not center_obj:
        raise HTTPException(status_code=404, detail="Fulfillment center not found")
    return center_obj

@router.put("/fulfillment-centers/{center_id}", response_model=FulfillmentCenterSchema)
@router.put("/fulfillment-centers/{center_id}", response_model=FulfillmentCenter)
def update_fulfillment_center(
    *,
    db: Session = Depends(get_db),
    center_id: str,
    center_in: FulfillmentCenterUpdate
) -> Any:
    """
    Update a fulfillment center.
    """
    center_obj = fulfillment_center.get(db, id=center_id)
    if not center_obj:
        raise HTTPException(status_code=404, detail="Fulfillment center not found")
    center_obj = fulfillment_center.update(db, db_obj=center_obj, obj_in=center_in)
    return center_obj

@router.delete("/fulfillment-centers/{center_id}", response_model=FulfillmentCenterSchema)
@router.delete("/fulfillment-centers/{center_id}", response_model=FulfillmentCenter)
def delete_fulfillment_center(
    *,
    db: Session = Depends(get_db),
    center_id: str
) -> Any:
    """
    Delete a fulfillment center.
    """
    center_obj = fulfillment_center.get(db, id=center_id)
    if not center_obj:
        raise HTTPException(status_code=404, detail="Fulfillment center not found")
    center_obj = fulfillment_center.remove(db, id=center_id)
    return center_obj

# Bulk operations for FulfillmentCenter
@router.post("/fulfillment-centers/bulk", response_model=List[FulfillmentCenterSchema])
@router.post("/fulfillment-centers/bulk", response_model=List[FulfillmentCenter])
def bulk_create_fulfillment_centers(
    *,
    db: Session = Depends(get_db),
    fulfillment_centers_in: List[FulfillmentCenterCreate]
) -> Any:
    """
    Create multiple fulfillment-centers at once.
    """
    return fulfillment_center.bulk_create(db, objs_in=fulfillment_centers_in)

@router.put("/fulfillment-centers/bulk", response_model=List[FulfillmentCenterSchema])
@router.put("/fulfillment-centers/bulk", response_model=List[FulfillmentCenter])
def bulk_update_fulfillment_centers(
    *,
    db: Session = Depends(get_db),
    fulfillment_centers_in: List[dict]
) -> Any:
    """
    Update multiple fulfillment-centers at once. Each object must contain 'id' field.
    """
    return fulfillment_center.bulk_update(db, objs_in=fulfillment_centers_in)

@router.delete("/fulfillment-centers/bulk")
def bulk_delete_fulfillment_centers(
    *,
    db: Session = Depends(get_db),
    ids: List[str]
) -> Any:
    """
    Delete multiple fulfillment-centers by their IDs.
    """
    count = fulfillment_center.bulk_delete(db, ids=ids)
    return {"deleted_count": count}
