from typing import List, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from schemas.inventory import InventoryTransaction, InventoryTransactionCreate, StockLocation, StockLocationCreate, StockLocationUpdate
from crud.inventory import inventory_transaction, stock_location

router = APIRouter()

# Stock Location endpoints
@router.get("/stock-locations/", response_model=List[StockLocation])
def read_stock_locations(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
) -> Any:
    """
    Retrieve stock locations.
    """
    locations = stock_location.get_multi(db, skip=skip, limit=limit)
    return locations

@router.post("/stock-locations/", response_model=StockLocation)
def create_stock_location(
    *,
    db: Session = Depends(get_db),
    location_in: StockLocationCreate
) -> Any:
    """
    Create new stock location.
    """
    location_obj = stock_location.create(db, obj_in=location_in)
    return location_obj

@router.get("/stock-locations/{location_id}", response_model=StockLocation)
def read_stock_location(
    *,
    db: Session = Depends(get_db),
    location_id: str
) -> Any:
    """
    Get stock location by ID.
    """
    location_obj = stock_location.get(db, id=location_id)
    if not location_obj:
        raise HTTPException(status_code=404, detail="Stock location not found")
    return location_obj

@router.put("/stock-locations/{location_id}", response_model=StockLocation)
def update_stock_location(
    *,
    db: Session = Depends(get_db),
    location_id: str,
    location_in: StockLocationUpdate
) -> Any:
    """
    Update a stock location.
    """
    location_obj = stock_location.get(db, id=location_id)
    if not location_obj:
        raise HTTPException(status_code=404, detail="Stock location not found")
    location_obj = stock_location.update(db, db_obj=location_obj, obj_in=location_in)
    return location_obj

@router.delete("/stock-locations/{location_id}", response_model=StockLocation)
def delete_stock_location(
    *,
    db: Session = Depends(get_db),
    location_id: str
) -> Any:
    """
    Delete a stock location.
    """
    location_obj = stock_location.get(db, id=location_id)
    if not location_obj:
        raise HTTPException(status_code=404, detail="Stock location not found")
    location_obj = stock_location.remove(db, id=location_id)
    return location_obj

# Inventory Transaction endpoints
@router.get("/inventory-transactions/", response_model=List[InventoryTransaction])
def read_inventory_transactions(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
) -> Any:
    """
    Retrieve inventory transactions.
    """
    transactions = inventory_transaction.get_multi(db, skip=skip, limit=limit)
    return transactions

@router.post("/inventory-transactions/", response_model=InventoryTransaction)
def create_inventory_transaction(
    *,
    db: Session = Depends(get_db),
    transaction_in: InventoryTransactionCreate
) -> Any:
    """
    Create new inventory transaction.
    """
    transaction_obj = inventory_transaction.create(db, obj_in=transaction_in)
    return transaction_obj

@router.get("/inventory-transactions/{transaction_id}", response_model=InventoryTransaction)
def read_inventory_transaction(
    *,
    db: Session = Depends(get_db),
    transaction_id: str
) -> Any:
    """
    Get inventory transaction by ID.
    """
    transaction_obj = inventory_transaction.get(db, id=transaction_id)
    if not transaction_obj:
        raise HTTPException(status_code=404, detail="Inventory transaction not found")
    return transaction_obj

# Bulk operations for InventoryTransaction
@router.post("/inventory-transactions/bulk", response_model=List[InventoryTransaction])
def bulk_create_inventory_transactions(
    *,
    db: Session = Depends(get_db),
    inventory_transactions_in: List[InventoryTransactionCreate]
) -> Any:
    """
    Create multiple inventory-transactions at once.
    """
    return inventory_transaction.bulk_create(db, objs_in=inventory_transactions_in)

@router.put("/inventory-transactions/bulk", response_model=List[InventoryTransaction])
def bulk_update_inventory_transactions(
    *,
    db: Session = Depends(get_db),
    inventory_transactions_in: List[dict]
) -> Any:
    """
    Update multiple inventory-transactions at once. Each object must contain 'id' field.
    """
    return inventory_transaction.bulk_update(db, objs_in=inventory_transactions_in)

@router.delete("/inventory-transactions/bulk")
def bulk_delete_inventory_transactions(
    *,
    db: Session = Depends(get_db),
    ids: List[str]
) -> Any:
    """
    Delete multiple inventory-transactions by their IDs.
    """
    count = inventory_transaction.bulk_delete(db, ids=ids)
    return {"deleted_count": count}

# Bulk operations for StockLocation
@router.post("/stock-locations/bulk", response_model=List[StockLocation])
def bulk_create_stock_locations(
    *,
    db: Session = Depends(get_db),
    stock_locations_in: List[StockLocationCreate]
) -> Any:
    """
    Create multiple stock-locations at once.
    """
    return stock_location.bulk_create(db, objs_in=stock_locations_in)

@router.put("/stock-locations/bulk", response_model=List[StockLocation])
def bulk_update_stock_locations(
    *,
    db: Session = Depends(get_db),
    stock_locations_in: List[dict]
) -> Any:
    """
    Update multiple stock-locations at once. Each object must contain 'id' field.
    """
    return stock_location.bulk_update(db, objs_in=stock_locations_in)

@router.delete("/stock-locations/bulk")
def bulk_delete_stock_locations(
    *,
    db: Session = Depends(get_db),
    ids: List[str]
) -> Any:
    """
    Delete multiple stock-locations by their IDs.
    """
    count = stock_location.bulk_delete(db, ids=ids)
    return {"deleted_count": count}
