from typing import List, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from schemas.returns import Return, ReturnCreate, ReturnUpdate, ReturnItem, ReturnItemCreate
from crud.returns import return_, return_item

router = APIRouter()

# Return endpoints
@router.get("/returns/", response_model=List[Return])
def read_returns(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
) -> Any:
    """
    Retrieve return requests.
    """
    returns = return_.get_multi(db, skip=skip, limit=limit)
    return returns

@router.post("/returns/", response_model=Return)
def create_return(
    *,
    db: Session = Depends(get_db),
    return_in: ReturnCreate
) -> Any:
    """
    Create new return request.
    """
    return_obj = return_.create(db, obj_in=return_in)
    return return_obj

@router.get("/returns/{return_id}", response_model=Return)
def read_return(
    *,
    db: Session = Depends(get_db),
    return_id: str
) -> Any:
    """
    Get return request by ID.
    """
    return_obj = return_.get(db, id=return_id)
    if not return_obj:
        raise HTTPException(status_code=404, detail="Return request not found")
    return return_obj

@router.put("/returns/{return_id}", response_model=Return)
def update_return(
    *,
    db: Session = Depends(get_db),
    return_id: str,
    return_in: ReturnUpdate
) -> Any:
    """
    Update a return request.
    """
    return_obj = return_.get(db, id=return_id)
    if not return_obj:
        raise HTTPException(status_code=404, detail="Return request not found")
    return_obj = return_.update(db, db_obj=return_obj, obj_in=return_in)
    return return_obj

@router.delete("/returns/{return_id}", response_model=Return)
def delete_return(
    *,
    db: Session = Depends(get_db),
    return_id: str
) -> Any:
    """
    Cancel a return request.
    """
    return_obj = return_.get(db, id=return_id)
    if not return_obj:
        raise HTTPException(status_code=404, detail="Return request not found")
    return_obj = return_.remove(db, id=return_id)
    return return_obj

# Return Item endpoints
@router.post("/returns/{return_id}/items/", response_model=ReturnItem)
def add_return_item(
    *,
    db: Session = Depends(get_db),
    return_id: str,
    item_in: ReturnItemCreate
) -> Any:
    """
    Add item to return request.
    """
    return_obj = return_.get(db, id=return_id)
    if not return_obj:
        raise HTTPException(status_code=404, detail="Return request not found")
    item_obj = return_item.create(db, obj_in=item_in)
    return item_obj

@router.delete("/return-items/{item_id}", response_model=ReturnItem)
def remove_return_item(
    *,
    db: Session = Depends(get_db),
    item_id: str
) -> Any:
    """
    Remove item from return request.
    """
    item_obj = return_item.get(db, id=item_id)
    if not item_obj:
        raise HTTPException(status_code=404, detail="Return item not found")
    item_obj = return_item.remove(db, id=item_id)
    return item_obj

# Bulk operations for Return
@router.post("/returns/bulk", response_model=List[Return])
def bulk_create_returns(
    *,
    db: Session = Depends(get_db),
    returns_in: List[ReturnCreate]
) -> Any:
    """
    Create multiple returns at once.
    """
    return return_.bulk_create(db, objs_in=returns_in)

@router.put("/returns/bulk", response_model=List[Return])
def bulk_update_returns(
    *,
    db: Session = Depends(get_db),
    returns_in: List[dict]
) -> Any:
    """
    Update multiple returns at once. Each object must contain 'id' field.
    """
    return return_.bulk_update(db, objs_in=returns_in)

@router.delete("/returns/bulk")
def bulk_delete_returns(
    *,
    db: Session = Depends(get_db),
    ids: List[str]
) -> Any:
    """
    Delete multiple returns by their IDs.
    """
    count = return_.bulk_delete(db, ids=ids)
    return {"deleted_count": count}

# Bulk operations for ReturnItem
@router.post("/return-items/bulk", response_model=List[ReturnItem])
def bulk_create_return_items(
    *,
    db: Session = Depends(get_db),
    return_items_in: List[ReturnItemCreate]
) -> Any:
    """
    Create multiple return-items at once.
    """
    return return_item.bulk_create(db, objs_in=return_items_in)

@router.put("/return-items/bulk", response_model=List[ReturnItem])
def bulk_update_return_items(
    *,
    db: Session = Depends(get_db),
    return_items_in: List[dict]
) -> Any:
    """
    Update multiple return-items at once. Each object must contain 'id' field.
    """
    return return_item.bulk_update(db, objs_in=return_items_in)

@router.delete("/return-items/bulk")
def bulk_delete_return_items(
    *,
    db: Session = Depends(get_db),
    ids: List[str]
) -> Any:
    """
    Delete multiple return-items by their IDs.
    """
    count = return_item.bulk_delete(db, ids=ids)
    return {"deleted_count": count}
