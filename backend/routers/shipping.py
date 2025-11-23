from typing import List, Any, Dict
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from database import get_db
from schemas.shipping import ShippingCarrier, ShippingCarrierCreate, ShippingCarrierUpdate, ShippingService, ShippingServiceCreate, ShippingServiceUpdate
from crud.shipping import shipping_carrier, shipping_service

router = APIRouter()

# Shipping Carrier endpoints
@router.get("/shipping-carriers/", response_model=List[ShippingCarrier])
def read_shipping_carriers(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
) -> Any:
    """
    Retrieve shipping carriers.
    """
    carriers = shipping_carrier.get_multi(db, skip=skip, limit=limit)
    return carriers

@router.post("/shipping-carriers/", response_model=ShippingCarrier)
def create_shipping_carrier(
    *,
    db: Session = Depends(get_db),
    carrier_in: ShippingCarrierCreate
) -> Any:
    """
    Create new shipping carrier.
    """
    carrier_obj = shipping_carrier.create(db, obj_in=carrier_in)
    return carrier_obj

# Bulk operations for ShippingCarrier
@router.post("/shipping-carriers/bulk", response_model=List[ShippingCarrier])
def bulk_create_shipping_carriers(
    *,
    db: Session = Depends(get_db),
    shipping_carriers_in: List[ShippingCarrierCreate]
) -> Any:
    """
    Create multiple shipping carriers at once.
    """
    return shipping_carrier.bulk_create(db, objs_in=shipping_carriers_in)

@router.put("/shipping-carriers/bulk", response_model=List[ShippingCarrier])
def bulk_update_shipping_carriers(
    *,
    db: Session = Depends(get_db),
    shipping_carriers_in: List[Dict[str, Any]]
) -> Any:
    """
    Update multiple shipping carriers at once. Each object must contain 'id' field.
    """
    return shipping_carrier.bulk_update(db, objs_in=shipping_carriers_in)

@router.delete("/shipping-carriers/bulk")
def bulk_delete_shipping_carriers(
    *,
    db: Session = Depends(get_db),
    ids: List[str] = Query(...)
) -> Any:
    """
    Delete multiple shipping carriers by their IDs.
    """
    count = shipping_carrier.bulk_delete(db, ids=ids)
    return {"deleted_count": count}

@router.get("/shipping-carriers/{carrier_id}", response_model=ShippingCarrier)
def read_shipping_carrier(
    *,
    db: Session = Depends(get_db),
    carrier_id: str
) -> Any:
    """
    Get shipping carrier by ID.
    """
    carrier_obj = shipping_carrier.get(db, id=carrier_id)
    if not carrier_obj:
        raise HTTPException(status_code=404, detail="Shipping carrier not found")
    return carrier_obj

@router.put("/shipping-carriers/{carrier_id}", response_model=ShippingCarrier)
def update_shipping_carrier(
    *,
    db: Session = Depends(get_db),
    carrier_id: str,
    carrier_in: ShippingCarrierUpdate
) -> Any:
    """
    Update a shipping carrier.
    """
    carrier_obj = shipping_carrier.get(db, id=carrier_id)
    if not carrier_obj:
        raise HTTPException(status_code=404, detail="Shipping carrier not found")
    carrier_obj = shipping_carrier.update(db, db_obj=carrier_obj, obj_in=carrier_in)
    return carrier_obj

@router.delete("/shipping-carriers/{carrier_id}", response_model=ShippingCarrier)
def delete_shipping_carrier(
    *,
    db: Session = Depends(get_db),
    carrier_id: str
) -> Any:
    """
    Delete a shipping carrier.
    """
    carrier_obj = shipping_carrier.get(db, id=carrier_id)
    if not carrier_obj:
        raise HTTPException(status_code=404, detail="Shipping carrier not found")
    carrier_obj = shipping_carrier.remove(db, id=carrier_id)
    return carrier_obj

# Shipping Service endpoints
@router.get("/shipping-services/", response_model=List[ShippingService])
def read_shipping_services(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
) -> Any:
    """
    Retrieve shipping services.
    """
    services = shipping_service.get_multi(db, skip=skip, limit=limit)
    return services

@router.post("/shipping-services/", response_model=ShippingService)
def create_shipping_service(
    *,
    db: Session = Depends(get_db),
    service_in: ShippingServiceCreate
) -> Any:
    """
    Create new shipping service.
    """
    service_obj = shipping_service.create(db, obj_in=service_in)
    return service_obj

# Bulk operations for ShippingService
@router.post("/shipping-services/bulk", response_model=List[ShippingService])
def bulk_create_shipping_services(
    *,
    db: Session = Depends(get_db),
    shipping_services_in: List[ShippingServiceCreate]
) -> Any:
    """
    Create multiple shipping services at once.
    """
    return shipping_service.bulk_create(db, objs_in=shipping_services_in)

@router.put("/shipping-services/bulk", response_model=List[ShippingService])
def bulk_update_shipping_services(
    *,
    db: Session = Depends(get_db),
    shipping_services_in: List[Dict[str, Any]]
) -> Any:
    """
    Update multiple shipping services at once. Each object must contain 'id' field.
    """
    return shipping_service.bulk_update(db, objs_in=shipping_services_in)

@router.delete("/shipping-services/bulk")
def bulk_delete_shipping_services(
    *,
    db: Session = Depends(get_db),
    ids: List[str] = Query(...)
) -> Any:
    """
    Delete multiple shipping services by their IDs.
    """
    count = shipping_service.bulk_delete(db, ids=ids)
    return {"deleted_count": count}

@router.get("/shipping-services/{service_id}", response_model=ShippingService)
def read_shipping_service(
    *,
    db: Session = Depends(get_db),
    service_id: str
) -> Any:
    """
    Get shipping service by ID.
    """
    service_obj = shipping_service.get(db, id=service_id)
    if not service_obj:
        raise HTTPException(status_code=404, detail="Shipping service not found")
    return service_obj

@router.put("/shipping-services/{service_id}", response_model=ShippingService)
def update_shipping_service(
    *,
    db: Session = Depends(get_db),
    service_id: str,
    service_in: ShippingServiceUpdate
) -> Any:
    """
    Update a shipping service.
    """
    service_obj = shipping_service.get(db, id=service_id)
    if not service_obj:
        raise HTTPException(status_code=404, detail="Shipping service not found")
    service_obj = shipping_service.update(db, db_obj=service_obj, obj_in=service_in)
    return service_obj

@router.delete("/shipping-services/{service_id}", response_model=ShippingService)
def delete_shipping_service(
    *,
    db: Session = Depends(get_db),
    service_id: str
) -> Any:
    """
    Delete a shipping service.
    """
    service_obj = shipping_service.get(db, id=service_id)
    if not service_obj:
        raise HTTPException(status_code=404, detail="Shipping service not found")
    service_obj = shipping_service.remove(db, id=service_id)
    return service_obj
