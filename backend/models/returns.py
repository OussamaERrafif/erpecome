from sqlalchemy import Column, String, Integer, ForeignKey, DECIMAL, DateTime, Date, JSON, Text, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from .base import Base, BaseModelWithUUID, TimestampMixin

# 9. Returns & Refunds

class Return(Base, BaseModelWithUUID, TimestampMixin):
    __tablename__ = "returns"

    order_id = Column(UUID(as_uuid=True), ForeignKey("orders.id"), nullable=False)
    client_id = Column(UUID(as_uuid=True), ForeignKey("clients.id"), nullable=False)
    return_reason = Column(String(100), nullable=False)
    return_condition = Column(String(50), nullable=False)
    status = Column(String(50), nullable=False)
    requested_amount = Column(DECIMAL(10, 2), nullable=False)
    approved_amount = Column(DECIMAL(10, 2))
    refund_amount = Column(DECIMAL(10, 2))
    customer_notes = Column(Text)
    admin_notes = Column(Text)
    tracking_number = Column(String(100))
    carrier = Column(String(100))
    estimated_refund_date = Column(Date)
    actual_refund_date = Column(DateTime(timezone=True))

    # Relationships
    order = relationship("Order", back_populates="returns", foreign_keys=[order_id])
    client = relationship("Client", back_populates="returns", foreign_keys=[client_id])
    items = relationship("ReturnItem", back_populates="return_", cascade="all, delete-orphan", foreign_keys="ReturnItem.return_id")
    refund = relationship("Refund", back_populates="return_", uselist=False, cascade="all, delete-orphan", foreign_keys="Refund.return_id")

class ReturnItem(Base, BaseModelWithUUID):
    __tablename__ = "return_items"

    return_id = Column(UUID(as_uuid=True), ForeignKey("returns.id"), nullable=False)
    order_item_id = Column(UUID(as_uuid=True), ForeignKey("order_items.id"), nullable=False)
    quantity = Column(Integer, nullable=False)
    reason = Column(String(100), nullable=False)
    condition = Column(String(50), nullable=False)
    refund_amount = Column(DECIMAL(10, 2), nullable=False)
    notes = Column(Text)

    # Relationships
    return_ = relationship("Return", back_populates="items", foreign_keys=[return_id])

class Refund(Base, BaseModelWithUUID, TimestampMixin):
    __tablename__ = "refunds"

    return_id = Column(UUID(as_uuid=True), ForeignKey("returns.id"), nullable=False)
    payment_id = Column(UUID(as_uuid=True), ForeignKey("payments.id"), nullable=False)
    amount = Column(DECIMAL(10, 2), nullable=False)
    status = Column(String(50), nullable=False)
    gateway_refund_id = Column(String(255))
    gateway_response = Column(JSON)
    failure_reason = Column(Text)
    processed_at = Column(DateTime(timezone=True))

    # Relationships
    return_ = relationship("Return", back_populates="refund", foreign_keys=[return_id])