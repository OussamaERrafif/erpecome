from datetime import datetime
from typing import Dict, List, Optional, Any
from uuid import UUID
from pydantic import BaseModel, Field

from .base import BaseModelWithUUID, TimestampMixin
from .enums import ReviewStatus, RatingScale

# 11. Reviews & Ratings

class ReviewBase(BaseModel):
    product_id: UUID
    client_id: UUID
    order_id: Optional[UUID] = None
    rating: int = Field(..., ge=1, le=5)
    title: Optional[str] = Field(None, max_length=255)
    content: str
    status: ReviewStatus = ReviewStatus.PENDING
    is_verified_purchase: bool = False
    helpful_votes: int = Field(default=0, ge=0)
    total_votes: int = Field(default=0, ge=0)
    images: Optional[List[str]] = None
    pros: Optional[List[str]] = None
    cons: Optional[List[str]] = None

class ReviewCreate(ReviewBase):
    pass

class ReviewUpdate(BaseModel):
    title: Optional[str] = Field(None, max_length=255)
    content: Optional[str] = None
    status: Optional[ReviewStatus] = None

class Review(ReviewBase, BaseModelWithUUID, TimestampMixin):
    class Config:
        from_attributes = True

class ReviewResponseBase(BaseModel):
    review_id: UUID
    client_id: Optional[UUID] = None
    user_id: Optional[UUID] = None
    content: str
    is_official: bool = False

class ReviewResponseCreate(ReviewResponseBase):
    pass

class ReviewResponseUpdate(BaseModel):
    content: Optional[str] = None

class ReviewResponse(ReviewResponseBase, BaseModelWithUUID, TimestampMixin):
    class Config:
        from_attributes = True

class ReviewVoteBase(BaseModel):
    review_id: UUID
    client_id: Optional[UUID] = None
    user_id: Optional[UUID] = None
    is_helpful: bool

class ReviewVoteCreate(ReviewVoteBase):
    pass

class ReviewVote(ReviewVoteBase, BaseModelWithUUID, TimestampMixin):
    class Config:
        from_attributes = True

class ProductRatingSummaryBase(BaseModel):
    product_id: UUID
    average_rating: float = Field(default=0.0, ge=0, le=5)
    total_reviews: int = Field(default=0, ge=0)
    rating_distribution: Dict[int, int] = Field(default_factory=dict)
    recommended_percentage: int = Field(default=0, ge=0, le=100)

class ProductRatingSummaryCreate(ProductRatingSummaryBase):
    pass

class ProductRatingSummaryUpdate(BaseModel):
    average_rating: Optional[float] = None
    total_reviews: Optional[int] = None
    rating_distribution: Optional[Dict[int, int]] = None
    recommended_percentage: Optional[int] = None

class ProductRatingSummary(ProductRatingSummaryBase, BaseModelWithUUID, TimestampMixin):
    class Config:
        from_attributes = True

class ReviewModerationBase(BaseModel):
    review_id: UUID
    moderator_id: UUID
    action: str = Field(..., max_length=50)
    reason: Optional[str] = Field(None, max_length=500)
    previous_status: ReviewStatus
    new_status: ReviewStatus

class ReviewModerationCreate(ReviewModerationBase):
    pass

class ReviewModeration(ReviewModerationBase, BaseModelWithUUID, TimestampMixin):
    class Config:
        from_attributes = True