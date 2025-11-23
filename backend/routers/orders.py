from typing import List, Any, Dict
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from database import get_db
from models.orders import Order, OrderItem
from schemas.orders import (
    Order, OrderCreate, OrderUpdate,
    OrderItem, OrderItemCreate, OrderItemUpdate
)
from crud.orders import order, order_item

router = APIRouter()

@router.get("/orders/", response_model=List[Order])
def read_orders(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
) -> Any:
    """
    Retrieve orders.
    """
    orders = order.get_multi(db, skip=skip, limit=limit)
    return orders

@router.post("/orders/", response_model=Order)
def create_order(
    *,
    db: Session = Depends(get_db),
    order_in: OrderCreate
) -> Any:
    """
    Create new order.
    """
    order_obj = order.get_by_order_number(db, order_number=order_in.order_number)
    if order_obj:
        raise HTTPException(
            status_code=400,
            detail="The order with this order number already exists in the system.",
        )
    order_obj = order.create(db, obj_in=order_in)
    return order_obj

# Bulk operations for Order (must come before {order_id} routes)
@router.post("/orders/bulk", response_model=List[Order])
def bulk_create_orders(
    *,
    db: Session = Depends(get_db),
    orders_in: List[OrderCreate]
) -> Any:
    """
    Create multiple orders at once.
    """
    return order.bulk_create(db, objs_in=orders_in)

@router.put("/orders/bulk", response_model=List[Order])
def bulk_update_orders(
    *,
    db: Session = Depends(get_db),
    orders_in: List[Dict[str, Any]]
) -> Any:
    """
    Update multiple orders at once. Each object must contain 'id' field.
    """
    return order.bulk_update(db, objs_in=orders_in)

@router.delete("/orders/bulk")
def bulk_delete_orders(
    *,
    db: Session = Depends(get_db),
    ids: List[str] = Query(...)
) -> Any:
    """
    Delete multiple orders by their IDs.
    """
    count = order.bulk_delete(db, ids=ids)
    return {"deleted_count": count}

@router.get("/orders/{order_id}", response_model=Order)
def read_order(
    *,
    db: Session = Depends(get_db),
    order_id: str
) -> Any:
    """
    Get order by ID.
    """
    order_obj = order.get(db, id=order_id)
    if not order_obj:
        raise HTTPException(status_code=404, detail="Order not found")
    return order_obj

@router.put("/orders/{order_id}", response_model=Order)
def update_order(
    *,
    db: Session = Depends(get_db),
    order_id: str,
    order_in: OrderUpdate
) -> Any:
    """
    Update an order.
    """
    order_obj = order.get(db, id=order_id)
    if not order_obj:
        raise HTTPException(status_code=404, detail="Order not found")
    order_obj = order.update(db, db_obj=order_obj, obj_in=order_in)
    return order_obj

@router.delete("/orders/{order_id}", response_model=Order)
def delete_order(
    *,
    db: Session = Depends(get_db),
    order_id: str
) -> Any:
    """
    Delete an order.
    """
    order_obj = order.get(db, id=order_id)
    if not order_obj:
        raise HTTPException(status_code=404, detail="Order not found")
    order_obj = order.remove(db, id=order_id)
    return order_obj

# Order Item endpoints
@router.get("/order-items/", response_model=List[OrderItem])
def read_order_items(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
) -> Any:
    """
    Retrieve order items.
    """
    items = order_item.get_multi(db, skip=skip, limit=limit)
    return items

@router.post("/order-items/", response_model=OrderItem)
def create_order_item(
    *,
    db: Session = Depends(get_db),
    item_in: OrderItemCreate
) -> Any:
    """
    Create new order item.
    """
    item = order_item.create(db, obj_in=item_in)
    return item

# Bulk operations for OrderItem (must come before {item_id} routes)
@router.post("/order-items/bulk", response_model=List[OrderItem])
def bulk_create_order_items(
    *,
    db: Session = Depends(get_db),
    order_items_in: List[OrderItemCreate]
) -> Any:
    """
    Create multiple order-items at once.
    """
    return order_item.bulk_create(db, objs_in=order_items_in)

@router.put("/order-items/bulk", response_model=List[OrderItem])
def bulk_update_order_items(
    *,
    db: Session = Depends(get_db),
    order_items_in: List[Dict[str, Any]]
) -> Any:
    """
    Update multiple order-items at once. Each object must contain 'id' field.
    """
    return order_item.bulk_update(db, objs_in=order_items_in)

@router.delete("/order-items/bulk")
def bulk_delete_order_items(
    *,
    db: Session = Depends(get_db),
    ids: List[str] = Query(...)
) -> Any:
    """
    Delete multiple order-items by their IDs.
    """
    count = order_item.bulk_delete(db, ids=ids)
    return {"deleted_count": count}

@router.get("/order-items/{item_id}", response_model=OrderItem)
def read_order_item(
    *,
    db: Session = Depends(get_db),
    item_id: str
) -> Any:
    """
    Get order item by ID.
    """
    item = order_item.get(db, id=item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Order item not found")
    return item

@router.put("/order-items/{item_id}", response_model=OrderItem)
def update_order_item(
    *,
    db: Session = Depends(get_db),
    item_id: str,
    item_in: OrderItemUpdate
) -> Any:
    """
    Update an order item.
    """
    item_obj = order_item.get(db, id=item_id)
    if not item_obj:
        raise HTTPException(status_code=404, detail="Order item not found")
    item_obj = order_item.update(db, db_obj=item_obj, obj_in=item_in)
    return item_obj

@router.delete("/order-items/{item_id}", response_model=OrderItem)
def delete_order_item(
    *,
    db: Session = Depends(get_db),
    item_id: str
) -> Any:
    """
    Delete an order item.
    """
    item_obj = order_item.get(db, id=item_id)
    if not item_obj:
        raise HTTPException(status_code=404, detail="Order item not found")
    item_obj = order_item.remove(db, id=item_id)
    return item_obj
