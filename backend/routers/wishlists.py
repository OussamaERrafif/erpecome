from typing import List, Any, Dict
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from database import get_db
from schemas.wishlists import Wishlist, WishlistCreate, WishlistUpdate, WishlistItem, WishlistItemCreate, WishlistShare, WishlistShareCreate
from crud.wishlists import wishlist, wishlist_item, wishlist_share

router = APIRouter()

@router.get("/wishlists/", response_model=List[Wishlist])
def read_wishlists(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
) -> Any:
    """
    Retrieve wishlists.
    """
    wishlists = wishlist.get_multi(db, skip=skip, limit=limit)
    return wishlists

@router.post("/wishlists/", response_model=Wishlist)
def create_wishlist(
    *,
    db: Session = Depends(get_db),
    wishlist_in: WishlistCreate
) -> Any:
    """
    Create new wishlist.
    """
    wishlist_obj = wishlist.create(db, obj_in=wishlist_in)
    return wishlist_obj

# Bulk operations for Wishlist
@router.post("/wishlists/bulk", response_model=List[Wishlist])
def bulk_create_wishlists(
    *,
    db: Session = Depends(get_db),
    wishlists_in: List[WishlistCreate]
) -> Any:
    """
    Create multiple wishlists at once.
    """
    return wishlist.bulk_create(db, objs_in=wishlists_in)

@router.put("/wishlists/bulk", response_model=List[Wishlist])
def bulk_update_wishlists(
    *,
    db: Session = Depends(get_db),
    wishlists_in: List[Dict[str, Any]]
) -> Any:
    """
    Update multiple wishlists at once. Each object must contain 'id' field.
    """
    return wishlist.bulk_update(db, objs_in=wishlists_in)

@router.delete("/wishlists/bulk")
def bulk_delete_wishlists(
    *,
    db: Session = Depends(get_db),
    ids: List[str] = Query(...)
) -> Any:
    """
    Delete multiple wishlists by their IDs.
    """
    count = wishlist.bulk_delete(db, ids=ids)
    return {"deleted_count": count}

@router.get("/wishlists/{wishlist_id}", response_model=Wishlist)
def read_wishlist(
    *,
    db: Session = Depends(get_db),
    wishlist_id: str
) -> Any:
    """
    Get wishlist by ID.
    """
    wishlist_obj = wishlist.get(db, id=wishlist_id)
    if not wishlist_obj:
        raise HTTPException(status_code=404, detail="Wishlist not found")
    return wishlist_obj

@router.put("/wishlists/{wishlist_id}", response_model=Wishlist)
def update_wishlist(
    *,
    db: Session = Depends(get_db),
    wishlist_id: str,
    wishlist_in: WishlistUpdate
) -> Any:
    """
    Update a wishlist.
    """
    wishlist_obj = wishlist.get(db, id=wishlist_id)
    if not wishlist_obj:
        raise HTTPException(status_code=404, detail="Wishlist not found")
    wishlist_obj = wishlist.update(db, db_obj=wishlist_obj, obj_in=wishlist_in)
    return wishlist_obj

@router.delete("/wishlists/{wishlist_id}", response_model=Wishlist)
def delete_wishlist(
    *,
    db: Session = Depends(get_db),
    wishlist_id: str
) -> Any:
    """
    Delete a wishlist.
    """
    wishlist_obj = wishlist.get(db, id=wishlist_id)
    if not wishlist_obj:
        raise HTTPException(status_code=404, detail="Wishlist not found")
    wishlist_obj = wishlist.remove(db, id=wishlist_id)
    return wishlist_obj

# Wishlist Item endpoints
@router.post("/wishlists/{wishlist_id}/items/", response_model=WishlistItem)
def add_item_to_wishlist(
    *,
    db: Session = Depends(get_db),
    wishlist_id: str,
    item_in: WishlistItemCreate
) -> Any:
    """
    Add item to wishlist.
    """
    wishlist_obj = wishlist.get(db, id=wishlist_id)
    if not wishlist_obj:
        raise HTTPException(status_code=404, detail="Wishlist not found")
    item_obj = wishlist_item.create(db, obj_in=item_in)
    return item_obj

@router.delete("/wishlist-items/{item_id}", response_model=WishlistItem)
def remove_wishlist_item(
    *,
    db: Session = Depends(get_db),
    item_id: str
) -> Any:
    """
    Remove item from wishlist.
    """
    item_obj = wishlist_item.get(db, id=item_id)
    if not item_obj:
        raise HTTPException(status_code=404, detail="Wishlist item not found")
    item_obj = wishlist_item.remove(db, id=item_id)
    return item_obj

# Bulk operations for WishlistItem
@router.post("/wishlist-items/bulk", response_model=List[WishlistItem])
def bulk_create_wishlist_items(
    *,
    db: Session = Depends(get_db),
    wishlist_items_in: List[WishlistItemCreate]
) -> Any:
    """
    Create multiple wishlist-items at once.
    """
    return wishlist_item.bulk_create(db, objs_in=wishlist_items_in)

@router.put("/wishlist-items/bulk", response_model=List[WishlistItem])
def bulk_update_wishlist_items(
    *,
    db: Session = Depends(get_db),
    wishlist_items_in: List[dict]
) -> Any:
    """
    Update multiple wishlist-items at once. Each object must contain 'id' field.
    """
    return wishlist_item.bulk_update(db, objs_in=wishlist_items_in)

@router.delete("/wishlist-items/bulk")
def bulk_delete_wishlist_items(
    *,
    db: Session = Depends(get_db),
    ids: List[str]
) -> Any:
    """
    Delete multiple wishlist-items by their IDs.
    """
    count = wishlist_item.bulk_delete(db, ids=ids)
    return {"deleted_count": count}

# Bulk operations for WishlistShare
@router.post("/wishlist-shares/bulk", response_model=List[WishlistShare])
def bulk_create_wishlist_shares(
    *,
    db: Session = Depends(get_db),
    wishlist_shares_in: List[WishlistShareCreate]
) -> Any:
    """
    Create multiple wishlist-shares at once.
    """
    return wishlist_share.bulk_create(db, objs_in=wishlist_shares_in)

@router.put("/wishlist-shares/bulk", response_model=List[WishlistShare])
def bulk_update_wishlist_shares(
    *,
    db: Session = Depends(get_db),
    wishlist_shares_in: List[dict]
) -> Any:
    """
    Update multiple wishlist-shares at once. Each object must contain 'id' field.
    """
    return wishlist_share.bulk_update(db, objs_in=wishlist_shares_in)

@router.delete("/wishlist-shares/bulk")
def bulk_delete_wishlist_shares(
    *,
    db: Session = Depends(get_db),
    ids: List[str]
) -> Any:
    """
    Delete multiple wishlist-shares by their IDs.
    """
    count = wishlist_share.bulk_delete(db, ids=ids)
    return {"deleted_count": count}
