from sqlalchemy import Column, String, Integer, ForeignKey, DECIMAL, DateTime, JSON, Text, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from .base import Base, BaseModelWithUUID, TimestampMixin

# 4. Inventory Management

class InventoryTransaction(Base, BaseModelWithUUID, TimestampMixin):
    __tablename__ = "inventory_transactions"

    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id"), nullable=False)
    variant_id = Column(UUID(as_uuid=True), ForeignKey("product_variants.id"))
    transaction_type = Column(String(50), nullable=False)  # stock_in, stock_out, adjustment, etc.
    quantity = Column(Integer, nullable=False)
    previous_quantity = Column(Integer, nullable=False)
    new_quantity = Column(Integer, nullable=False)
    reference_type = Column(String(50))  # order, purchase_order, manual_adjustment, etc.
    reference_id = Column(UUID(as_uuid=True))
    location_id = Column(UUID(as_uuid=True), ForeignKey("stock_locations.id"))
    notes = Column(Text)
    performed_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))

    # Relationships
    product = relationship("Product", back_populates="inventory_transactions", foreign_keys=[product_id])
    variant = relationship("ProductVariant", back_populates="inventory_transactions", foreign_keys=[variant_id])
    location = relationship("StockLocation", back_populates="transactions", foreign_keys=[location_id])

class StockLocation(Base, BaseModelWithUUID, TimestampMixin):
    __tablename__ = "stock_locations"

    name = Column(String(255), nullable=False)
    code = Column(String(50), unique=True, nullable=False)
    location_type = Column(String(50), nullable=False)  # warehouse, store, fulfillment_center
    address_line_1 = Column(String(255))
    address_line_2 = Column(String(255))
    city = Column(String(100))
    state = Column(String(100))
    postal_code = Column(String(20))
    country = Column(String(100))
    is_active = Column(Boolean, default=True, nullable=False)
    priority = Column(Integer, default=0)  # for fulfillment priority

    # Relationships
    transactions = relationship("InventoryTransaction", back_populates="location", foreign_keys="InventoryTransaction.location_id")

# Remove the redundant back reference at the bottom since it's now defined above
