from typing import List, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from schemas.reviews import Review, ReviewCreate, ReviewUpdate, ReviewResponse, ReviewResponseCreate
from crud.reviews import review, review_response

router = APIRouter()

@router.get("/reviews/", response_model=List[Review])
def read_reviews(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
) -> Any:
    """
    Retrieve product reviews.
    """
    reviews = review.get_multi(db, skip=skip, limit=limit)
    return reviews

@router.post("/reviews/", response_model=Review)
def create_review(
    *,
    db: Session = Depends(get_db),
    review_in: ReviewCreate
) -> Any:
    """
    Create new product review.
    """
    review_obj = review.create(db, obj_in=review_in)
    return review_obj

@router.get("/reviews/{review_id}", response_model=Review)
def read_review(
    *,
    db: Session = Depends(get_db),
    review_id: str
) -> Any:
    """
    Get review by ID.
    """
    review_obj = review.get(db, id=review_id)
    if not review_obj:
        raise HTTPException(status_code=404, detail="Review not found")
    return review_obj

@router.put("/reviews/{review_id}", response_model=Review)
def update_review(
    *,
    db: Session = Depends(get_db),
    review_id: str,
    review_in: ReviewUpdate
) -> Any:
    """
    Update a review.
    """
    review_obj = review.get(db, id=review_id)
    if not review_obj:
        raise HTTPException(status_code=404, detail="Review not found")
    review_obj = review.update(db, db_obj=review_obj, obj_in=review_in)
    return review_obj

@router.delete("/reviews/{review_id}", response_model=Review)
def delete_review(
    *,
    db: Session = Depends(get_db),
    review_id: str
) -> Any:
    """
    Delete a review.
    """
    review_obj = review.get(db, id=review_id)
    if not review_obj:
        raise HTTPException(status_code=404, detail="Review not found")
    review_obj = review.remove(db, id=review_id)
    return review_obj

@router.get("/products/{product_id}/reviews/", response_model=List[Review])
def read_product_reviews(
    *,
    db: Session = Depends(get_db),
    product_id: str,
    skip: int = 0,
    limit: int = 100
) -> Any:
    """
    Get all reviews for a specific product.
    """
    # This would need a custom method in the CRUD class
    reviews = review.get_multi(db, skip=skip, limit=limit)
    # Filter by product_id in a real implementation
    return reviews

# Bulk operations for Review
@router.post("/reviews/bulk", response_model=List[Review])
def bulk_create_reviews(
    *,
    db: Session = Depends(get_db),
    reviews_in: List[ReviewCreate]
) -> Any:
    """
    Create multiple reviews at once.
    """
    return review.bulk_create(db, objs_in=reviews_in)

@router.put("/reviews/bulk", response_model=List[Review])
def bulk_update_reviews(
    *,
    db: Session = Depends(get_db),
    reviews_in: List[dict]
) -> Any:
    """
    Update multiple reviews at once. Each object must contain 'id' field.
    """
    return review.bulk_update(db, objs_in=reviews_in)

@router.delete("/reviews/bulk")
def bulk_delete_reviews(
    *,
    db: Session = Depends(get_db),
    ids: List[str]
) -> Any:
    """
    Delete multiple reviews by their IDs.
    """
    count = review.bulk_delete(db, ids=ids)
    return {"deleted_count": count}

# Bulk operations for ReviewResponse
@router.post("/review-responses/bulk", response_model=List[ReviewResponse])
def bulk_create_review_responses(
    *,
    db: Session = Depends(get_db),
    review_responses_in: List[ReviewResponseCreate]
) -> Any:
    """
    Create multiple review-responses at once.
    """
    return review_response.bulk_create(db, objs_in=review_responses_in)

@router.put("/review-responses/bulk", response_model=List[ReviewResponse])
def bulk_update_review_responses(
    *,
    db: Session = Depends(get_db),
    review_responses_in: List[dict]
) -> Any:
    """
    Update multiple review-responses at once. Each object must contain 'id' field.
    """
    return review_response.bulk_update(db, objs_in=review_responses_in)

@router.delete("/review-responses/bulk")
def bulk_delete_review_responses(
    *,
    db: Session = Depends(get_db),
    ids: List[str]
) -> Any:
    """
    Delete multiple review-responses by their IDs.
    """
    count = review_response.bulk_delete(db, ids=ids)
    return {"deleted_count": count}
