from sqlalchemy import Column, String, Integer, ForeignKey, DECIMAL, DateTime, JSON, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from .base import Base, BaseModelWithUUID, TimestampMixin

# 6. Shopping Cart

class Cart(Base, BaseModelWithUUID, TimestampMixin):
    __tablename__ = "carts"

    client_id = Column(UUID(as_uuid=True), ForeignKey("clients.id"), nullable=False)
    session_id = Column(String(255))  # for guest carts
    total_items = Column(Integer, default=0)
    total_amount = Column(DECIMAL(10, 2), default=0)
    currency = Column(String(3), default="USD")
    expires_at = Column(DateTime(timezone=True))

    # Relationships
    client = relationship("Client", back_populates="cart", foreign_keys=[client_id])
    items = relationship("CartItem", back_populates="cart", cascade="all, delete-orphan", foreign_keys="CartItem.cart_id")

class CartItem(Base, BaseModelWithUUID, TimestampMixin):
    __tablename__ = "cart_items"

    cart_id = Column(UUID(as_uuid=True), ForeignKey("carts.id"), nullable=False)
    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id"), nullable=False)
    variant_id = Column(UUID(as_uuid=True), ForeignKey("product_variants.id"))
    quantity = Column(Integer, nullable=False)
    unit_price = Column(DECIMAL(10, 2), nullable=False)
    total_price = Column(DECIMAL(10, 2), nullable=False)
    product_name = Column(String(255), nullable=False)
    variant_attributes = Column(JSON)
    is_selected = Column(Boolean, default=True, nullable=False)

    # Relationships
    cart = relationship("Cart", back_populates="items", foreign_keys=[cart_id])
    product = relationship("Product", back_populates="cart_items", foreign_keys=[product_id])
    variant = relationship("ProductVariant", back_populates="cart_items", foreign_keys=[variant_id])