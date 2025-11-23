from sqlalchemy import Column, String, Integer, ForeignKey, DECIMAL, DateTime, JSON, Text, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from .base import Base, BaseModelWithUUID, TimestampMixin

# 12. Wishlists

class Wishlist(Base, BaseModelWithUUID, TimestampMixin):
    __tablename__ = "wishlists"

    client_id = Column(UUID(as_uuid=True), ForeignKey("clients.id"), nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    is_public = Column(Boolean, default=False, nullable=False)
    is_default = Column(Boolean, default=False, nullable=False)

    # Relationships
    client = relationship("Client", back_populates="wishlists", foreign_keys=[client_id])
    items = relationship("WishlistItem", back_populates="wishlist", cascade="all, delete-orphan", foreign_keys="WishlistItem.wishlist_id")
    shares = relationship("WishlistShare", back_populates="wishlist", cascade="all, delete-orphan", foreign_keys="WishlistShare.wishlist_id")

class WishlistItem(Base, BaseModelWithUUID):
    __tablename__ = "wishlist_items"

    wishlist_id = Column(UUID(as_uuid=True), ForeignKey("wishlists.id"), nullable=False)
    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id"), nullable=False)
    variant_id = Column(UUID(as_uuid=True), ForeignKey("product_variants.id"))
    quantity = Column(Integer, default=1)
    priority = Column(Integer, default=1)
    notes = Column(Text)
    added_at = Column(DateTime(timezone=True), nullable=False)

    # Relationships
    wishlist = relationship("Wishlist", back_populates="items", foreign_keys=[wishlist_id])
    product = relationship("Product", back_populates="wishlist_items", foreign_keys=[product_id])
    variant = relationship("ProductVariant", back_populates="wishlist_items", foreign_keys=[variant_id])

class WishlistShare(Base, BaseModelWithUUID, TimestampMixin):
    __tablename__ = "wishlist_shares"

    wishlist_id = Column(UUID(as_uuid=True), ForeignKey("wishlists.id"), nullable=False)
    shared_with_user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    permission_level = Column(String(50), nullable=False)
    expires_at = Column(DateTime(timezone=True))

    # Relationships
    wishlist = relationship("Wishlist", back_populates="shares", foreign_keys=[wishlist_id])