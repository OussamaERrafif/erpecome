from typing import List, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from uuid import UUID

from database import get_db
from schemas.cart import Cart, CartCreate, CartUpdate, CartItem, CartItemCreate, CartItemUpdate
from crud.cart import cart, cart_item
from crud.products import product

router = APIRouter()

# Cart endpoints
@router.get("/carts/", response_model=List[Cart])
def read_carts(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
) -> Any:
    """
    Retrieve shopping carts.
    """
    carts = cart.get_multi(db, skip=skip, limit=limit)
    return carts

@router.post("/carts/", response_model=Cart)
def create_cart(
    *,
    db: Session = Depends(get_db),
    cart_in: CartCreate
) -> Any:
    """
    Create new shopping cart.
    """
    cart_obj = cart.create(db, obj_in=cart_in)
    return cart_obj

@router.get("/carts/{cart_id}", response_model=Cart)
def read_cart(
    *,
    db: Session = Depends(get_db),
    cart_id: str
) -> Any:
    """
    Get cart by ID.
    """
    cart_obj = cart.get(db, id=cart_id)
    if not cart_obj:
        raise HTTPException(status_code=404, detail="Cart not found")
    return cart_obj

@router.put("/carts/{cart_id}", response_model=Cart)
def update_cart(
    *,
    db: Session = Depends(get_db),
    cart_id: str,
    cart_in: CartUpdate
) -> Any:
    """
    Update a cart.
    """
    cart_obj = cart.get(db, id=cart_id)
    if not cart_obj:
        raise HTTPException(status_code=404, detail="Cart not found")
    cart_obj = cart.update(db, db_obj=cart_obj, obj_in=cart_in)
    return cart_obj

@router.delete("/carts/{cart_id}", response_model=Cart)
def delete_cart(
    *,
    db: Session = Depends(get_db),
    cart_id: str
) -> Any:
    """
    Delete a cart.
    """
    cart_obj = cart.get(db, id=cart_id)
    if not cart_obj:
        raise HTTPException(status_code=404, detail="Cart not found")
    cart_obj = cart.remove(db, id=cart_id)
    return cart_obj

# Cart Item endpoints
@router.post("/carts/{cart_id}/items/", response_model=CartItem)
def add_item_to_cart(
    *,
    db: Session = Depends(get_db),
    cart_id: str,
    item_in: CartItemCreate
) -> Any:
    """
    Add item to cart.
    """
    from models.cart import CartItem as CartItemModel
    
    cart_obj = cart.get(db, id=cart_id)
    if not cart_obj:
        raise HTTPException(status_code=404, detail="Cart not found")
    
    # Get product to fetch price and name
    product_obj = product.get(db, id=item_in.product_id)
    if not product_obj:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Calculate prices
    unit_price = item_in.unit_price or product_obj.price
    total_price = unit_price * item_in.quantity
    
    # Create cart item directly using the model
    item_obj = CartItemModel(
        cart_id=cart_id,
        product_id=item_in.product_id,
        variant_id=item_in.variant_id,
        quantity=item_in.quantity,
        unit_price=unit_price,
        total_price=total_price,
        product_name=product_obj.name,
        customizations=item_in.customizations
    )
    db.add(item_obj)
    db.commit()
    db.refresh(item_obj)
    return item_obj

@router.put("/cart-items/{item_id}", response_model=CartItem)
def update_cart_item(
    *,
    db: Session = Depends(get_db),
    item_id: str,
    item_in: CartItemUpdate
) -> Any:
    """
    Update cart item quantity.
    """
    item_obj = cart_item.get(db, id=item_id)
    if not item_obj:
        raise HTTPException(status_code=404, detail="Cart item not found")
    item_obj = cart_item.update(db, db_obj=item_obj, obj_in=item_in)
    return item_obj

@router.delete("/cart-items/{item_id}", response_model=CartItem)
def remove_cart_item(
    *,
    db: Session = Depends(get_db),
    item_id: str
) -> Any:
    """
    Remove item from cart.
    """
    item_obj = cart_item.get(db, id=item_id)
    if not item_obj:
        raise HTTPException(status_code=404, detail="Cart item not found")
    item_obj = cart_item.remove(db, id=item_id)
    return item_obj

# Bulk operations for Cart
@router.post("/carts/bulk", response_model=List[Cart])
def bulk_create_carts(
    *,
    db: Session = Depends(get_db),
    carts_in: List[CartCreate]
) -> Any:
    """
    Create multiple carts at once.
    """
    return cart.bulk_create(db, objs_in=carts_in)

@router.put("/carts/bulk", response_model=List[Cart])
def bulk_update_carts(
    *,
    db: Session = Depends(get_db),
    carts_in: List[dict]
) -> Any:
    """
    Update multiple carts at once. Each object must contain 'id' field.
    """
    return cart.bulk_update(db, objs_in=carts_in)

@router.delete("/carts/bulk")
def bulk_delete_carts(
    *,
    db: Session = Depends(get_db),
    ids: List[str]
) -> Any:
    """
    Delete multiple carts by their IDs.
    """
    count = cart.bulk_delete(db, ids=ids)
    return {"deleted_count": count}

# Bulk operations for CartItem
@router.post("/cart-items/bulk", response_model=List[CartItem])
def bulk_create_cart_items(
    *,
    db: Session = Depends(get_db),
    cart_items_in: List[CartItemCreate]
) -> Any:
    """
    Create multiple cart-items at once.
    """
    return cart_item.bulk_create(db, objs_in=cart_items_in)

@router.put("/cart-items/bulk", response_model=List[CartItem])
def bulk_update_cart_items(
    *,
    db: Session = Depends(get_db),
    cart_items_in: List[dict]
) -> Any:
    """
    Update multiple cart-items at once. Each object must contain 'id' field.
    """
    return cart_item.bulk_update(db, objs_in=cart_items_in)

@router.delete("/cart-items/bulk")
def bulk_delete_cart_items(
    *,
    db: Session = Depends(get_db),
    ids: List[str]
) -> Any:
    """
    Delete multiple cart-items by their IDs.
    """
    count = cart_item.bulk_delete(db, ids=ids)
    return {"deleted_count": count}
