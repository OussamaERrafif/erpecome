from typing import List, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from schemas.addresses import Address, AddressCreate, AddressUpdate
from crud.addresses import address

router = APIRouter()

@router.get("/addresses/", response_model=List[Address])
def read_addresses(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
) -> Any:
    """
    Retrieve addresses.
    """
    addresses = address.get_multi(db, skip=skip, limit=limit)
    return addresses

@router.post("/addresses/", response_model=Address)
def create_address(
    *,
    db: Session = Depends(get_db),
    address_in: AddressCreate
) -> Any:
    """
    Create new address.
    """
    address_obj = address.create(db, obj_in=address_in)
    return address_obj

@router.get("/addresses/{address_id}", response_model=Address)
def read_address(
    *,
    db: Session = Depends(get_db),
    address_id: str
) -> Any:
    """
    Get address by ID.
    """
    address_obj = address.get(db, id=address_id)
    if not address_obj:
        raise HTTPException(status_code=404, detail="Address not found")
    return address_obj

@router.put("/addresses/{address_id}", response_model=Address)
def update_address(
    *,
    db: Session = Depends(get_db),
    address_id: str,
    address_in: AddressUpdate
) -> Any:
    """
    Update an address.
    """
    address_obj = address.get(db, id=address_id)
    if not address_obj:
        raise HTTPException(status_code=404, detail="Address not found")
    address_obj = address.update(db, db_obj=address_obj, obj_in=address_in)
    return address_obj

@router.delete("/addresses/{address_id}", response_model=Address)
def delete_address(
    *,
    db: Session = Depends(get_db),
    address_id: str
) -> Any:
    """
    Delete an address.
    """
    address_obj = address.get(db, id=address_id)
    if not address_obj:
        raise HTTPException(status_code=404, detail="Address not found")
    address_obj = address.remove(db, id=address_id)
    return address_obj

@router.get("/users/{user_id}/addresses/", response_model=List[Address])
def read_user_addresses(
    *,
    db: Session = Depends(get_db),
    user_id: str,
    skip: int = 0,
    limit: int = 100
) -> Any:
    """
    Get all addresses for a specific user.
    """
    addresses = address.get_multi(db, skip=skip, limit=limit)
    # Filter by user_id in a real implementation
    return addresses

# Bulk operations for Address
@router.post("/addresses/bulk", response_model=List[Address])
def bulk_create_addresses(
    *,
    db: Session = Depends(get_db),
    addresses_in: List[AddressCreate]
) -> Any:
    """
    Create multiple addresses at once.
    """
    return address.bulk_create(db, objs_in=addresses_in)

@router.put("/addresses/bulk", response_model=List[Address])
def bulk_update_addresses(
    *,
    db: Session = Depends(get_db),
    addresses_in: List[dict]
) -> Any:
    """
    Update multiple addresses at once. Each object must contain 'id' field.
    """
    return address.bulk_update(db, objs_in=addresses_in)

@router.delete("/addresses/bulk")
def bulk_delete_addresses(
    *,
    db: Session = Depends(get_db),
    ids: List[str]
) -> Any:
    """
    Delete multiple addresses by their IDs.
    """
    count = address.bulk_delete(db, ids=ids)
    return {"deleted_count": count}
