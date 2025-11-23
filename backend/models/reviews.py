from sqlalchemy import Column, String, Integer, ForeignKey, DECIMAL, DateTime, JSON, Text, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from .base import Base, BaseModelWithUUID, TimestampMixin

# 11. Reviews & Ratings

class Review(Base, BaseModelWithUUID, TimestampMixin):
    __tablename__ = "reviews"

    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id"), nullable=False)
    client_id = Column(UUID(as_uuid=True), ForeignKey("clients.id"), nullable=False)
    order_id = Column(UUID(as_uuid=True), ForeignKey("orders.id"))
    rating = Column(Integer, nullable=False)
    title = Column(String(255))
    content = Column(Text, nullable=False)
    status = Column(String(50), nullable=False)
    is_verified_purchase = Column(Boolean, default=False, nullable=False)
    helpful_votes = Column(Integer, default=0)
    total_votes = Column(Integer, default=0)
    images = Column(JSON)
    pros = Column(JSON)
    cons = Column(JSON)

    # Relationships
    product = relationship("Product", back_populates="reviews", foreign_keys=[product_id])
    client = relationship("Client", back_populates="reviews", foreign_keys=[client_id])
    responses = relationship("ReviewResponse", back_populates="review", cascade="all, delete-orphan", foreign_keys="ReviewResponse.review_id")
    votes = relationship("ReviewVote", back_populates="review", cascade="all, delete-orphan", foreign_keys="ReviewVote.review_id")
    moderations = relationship("ReviewModeration", back_populates="review", cascade="all, delete-orphan", foreign_keys="ReviewModeration.review_id")

class ReviewResponse(Base, BaseModelWithUUID, TimestampMixin):
    __tablename__ = "review_responses"

    review_id = Column(UUID(as_uuid=True), ForeignKey("reviews.id"), nullable=False)
    client_id = Column(UUID(as_uuid=True), ForeignKey("clients.id"))
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    content = Column(Text, nullable=False)
    is_official = Column(Boolean, default=False, nullable=False)

    # Relationships
    review = relationship("Review", back_populates="responses", foreign_keys=[review_id])
    client = relationship("Client", foreign_keys=[client_id])
    user = relationship("User", foreign_keys=[user_id])

class ReviewVote(Base, BaseModelWithUUID, TimestampMixin):
    __tablename__ = "review_votes"

    review_id = Column(UUID(as_uuid=True), ForeignKey("reviews.id"), nullable=False)
    client_id = Column(UUID(as_uuid=True), ForeignKey("clients.id"))
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    is_helpful = Column(Boolean, nullable=False)

    # Relationships
    review = relationship("Review", back_populates="votes", foreign_keys=[review_id])
    client = relationship("Client", foreign_keys=[client_id])
    user = relationship("User", foreign_keys=[user_id])

class ProductRatingSummary(Base, BaseModelWithUUID, TimestampMixin):
    __tablename__ = "product_rating_summaries"

    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id"), unique=True, nullable=False)
    average_rating = Column(DECIMAL(3, 2), default=0)
    total_reviews = Column(Integer, default=0)
    rating_distribution = Column(JSON, default=dict)
    recommended_percentage = Column(Integer, default=0)

class ReviewModeration(Base, BaseModelWithUUID, TimestampMixin):
    __tablename__ = "review_moderations"

    review_id = Column(UUID(as_uuid=True), ForeignKey("reviews.id"), nullable=False)
    moderator_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    action = Column(String(50), nullable=False)
    reason = Column(Text)
    previous_status = Column(String(50), nullable=False)
    new_status = Column(String(50), nullable=False)

    # Relationships
    review = relationship("Review", back_populates="moderations", foreign_keys=[review_id])